"""NVIDIA model order of the code reel (code reels workflow only). The live model list is matched by name, so no model ID
is guessed. code_reel_probe.py tests the matches at the start of the run; the ones that answer are used for every script
and code request, in this order, on every NVIDIA key. A failing model gives way to the next working one. OpenRouter and
the picture review are unchanged. Edit ORDER to change the default order."""
import os
import re
import time

import requests

NVIDIA = 'https://integrate.api.nvidia.com/v1/chat/completions'
LIST = 'https://integrate.api.nvidia.com/v1/models'
# each entry: pieces that must all be in the model ID, with everything but letters and digits removed
ORDER = (('glm53', 'flash'), ('nemotron35super', '120b'), ('inkling', 'mini'), ('inkling', 'small'),
         ('nemotron3ultra',), ('deepseek', 'v41flash'), ('kimik31',), ('step5',), ('qwen4', '35b'),
         ('nemotron35lightning',), ('minimaxm31',), ('nemotron', 'bolt'), ('lagunaxs21',), ('nemotron3', 'nano', 'omni'))
KNOWN = ('z-ai/glm-5.3-flash', 'nvidia/nemotron-3.5-super-vl-120b-a12b')   # used if the list cannot be read
WORKING = []   # model IDs that answered the start check, in order
SMALLEST = 8000   # a model is never asked for an answer limit below this


def keys():
    return [os.environ.get(n) for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3') if os.environ.get(n)]


def match(ids):
    out = []
    plain = [(re.sub(r'[^a-z0-9]', '', i.split('/')[-1].lower()), i) for i in sorted(ids, key=len)]
    for parts in ORDER:
        found = next((i for p, i in plain if all(s in p for s in parts) and i not in out), None)
        if found:
            out.append(found)
        else:
            print('[nvidia] not in the model list:', ' '.join(parts), flush=True)
    return out


def candidates():
    for key in keys():
        try:
            r = requests.get(LIST, headers={'Authorization': 'Bearer ' + key}, timeout=60)
            r.raise_for_status()
            found = match([m['id'] for m in r.json()['data']])
            if found:
                return found
        except Exception as ex:  # noqa
            print('[nvidia] model list not read |', str(ex)[:150], flush=True)
    return list(KNOWN) if keys() else []


def install(base, ag):
    """Call before code_reel_chain.install and code_reel_parallel.install."""
    if not WORKING:
        print('[nvidia] no model passed the check: keeping the built-in order', flush=True)
        return
    import code_reel_chain as chain
    import code_reel_parallel as par
    print('[nvidia] order: ' + ', '.join(WORKING), flush=True)
    old_writers = chain.writers

    def writers(ag_, orm):
        first = [(NVIDIA, k, m) for m in WORKING for k in keys()]
        return first + [p for p in old_writers(ag_, orm) if p[0] != NVIDIA]

    def new_order(base_, ag_, run):
        def go(*args):
            before = ag_.providers

            def providers():
                first = [('nvidia-key%d' % (n + 1), NVIDIA, k, m) for m in WORKING for n, k in enumerate(keys())]
                rest = [p for p in before() if p[1] != NVIDIA]
                return first + sorted(rest, key=lambda p: not p[0].startswith('groq'))

            ag_.providers = providers
            return run(*args)
        return go

    old_fail = par.Lane.fail

    def init(self, base_, ag_, orm):
        self.base, self.ag, self.orm, self.used = base_, ag_, orm, 0
        self.lanes = []
        for key in keys():
            models = [m for m in WORKING if (key, m) not in ag_.DEAD]
            if models:
                self.lanes.append(par.Lane(NVIDIA, key, models))
        if os.environ.get('OPENROUTER_API_KEY') and orm.MODELS:
            self.lanes.append(par.Lane(orm.URL, os.environ['OPENROUTER_API_KEY'], orm.MODELS))
        if not self.lanes:
            raise SystemExit('no writer key: add NVIDIA_API_KEY or OPENROUTER_API_KEY')

    def fail(self, seconds=60, drop=False):
        # a server or request error (not a rate limit): the next working model takes over at once
        if self.url == NVIDIA and seconds == 130 and not drop:
            errors = self.__dict__.setdefault('errors', {})
            errors[self.model] = errors.get(self.model, 0) + 1
            if errors[self.model] >= 2:          # failed twice: off this key, so a full outage cannot loop for ever
                seconds, drop = 5, True
            elif len(self.models) > 1:
                self.models.append(self.models.pop(0))
                self.faults, self.free_at = 0, time.time() + 5
                return
        old_fail(self, seconds, drop)

    old_run = par.Writers.run

    def run(self, tasks, after=None):
        # Two bad answers from the model in front, then the pieces still missing go to the next model, and then to the
        # one after it. The order is put back afterwards, so every other piece still starts with the first model.
        done = old_run(self, tasks, after)
        for step in (1, 2):
            left = {name: task for name, task in tasks.items() if name not in done}
            if not left:
                break
            lanes = [(lane, list(lane.models)) for lane in self.lanes if lane.url == NVIDIA and lane.models]
            for lane, _ in lanes:
                cut = step % len(lane.models)
                lane.models[:] = lane.models[cut:] + lane.models[:cut]
            print('[nvidia] %d piece(s) still missing: trying the next model' % len(left), flush=True)
            try:
                done.update(old_run(self, left, after))
            finally:
                for lane, order in lanes:
                    lane.models[:] = [m for m in order if m in lane.models]
        return done

    # A refused answer size is remembered for that model only, not for the key that was using it.
    def get_cap(self):
        return self.__dict__.get('caps', {}).get(self.models[0] if self.models else None, 32000)

    def set_cap(self, value):
        self.__dict__.setdefault('caps', {})[self.models[0] if self.models else None] = value

    send = base.stream
    limits = {}   # model -> the largest answer size it took after refusing a bigger one

    def stream(url, key, body):
        # Every step asks for the size it needs. Only a model that refuses it gets less.
        if url != NVIDIA or isinstance(body['messages'][-1]['content'], list):
            return send(url, key, body)
        model, need = body['model'], body['max_tokens']
        room = min(need, limits.get(model, need))
        while True:
            r, text = send(url, key, dict(body, max_tokens=room))
            if r.status_code != 400 or room <= SMALLEST:
                break
            room = max(SMALLEST, room // 2)
            print('[nvidia] %s refused the request: trying a limit of %d' % (model, room), flush=True)
        if r.status_code < 400 and room < need:
            limits[model] = room
        return r, text

    par.TRIES = 2   # bad answers per model

    base.stream = stream
    chain.writers, chain.new_order = writers, new_order
    par.Writers.__init__, par.Writers.run, par.Lane.fail = init, run, fail
    par.Lane.cap = property(get_cap, set_cap)
