"""Model order of the code video reels, and only of them: auto and story reels keep their own list
(auto_reels_strong.py), so a change here does not touch them. Installed by code_reel_probe.py.

  Order: NVIDIA's big models, OpenRouter's big models, NVIDIA's other models, OpenRouter's other models.
  Scripts, storyboard and drawing kit wait up to 10 minutes for NVIDIA's big models before moving down.
  Scenes are written on every NVIDIA key at once. OpenRouter only takes what NVIDIA's big models could not do.
  A big NVIDIA model is not dropped at once: with no reply it rests 2 minutes, then 10, and goes on the third time.
  A rate limit or server error rests that model alone, and it goes after 10 minutes of such rests.

Edit the lists below to change the order. A model is matched on its name with only letters and digits."""
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import code_reel_nvidia as nv

NVIDIA_BIG = (r'^nemotron35super', r'^glm53flash', r'kimik3', r'step5', r'inkling.*small', r'minimaxm3')
OPENROUTER_BIG = (r'^glm53$', r'intellect4', r'^nemotron35super')
# retired or not offered to this account: never asked
NVIDIA_GONE = (r'^glm53$', r'nemotron3ultra', r'deepseekv41')
OPENROUTER_GONE = (r'nemotron3ultra',)

WAIT = 600                    # most seconds spent waiting for NVIDIA's big models
WAIT_STEPS = ('script', 'script critic', 'storyboard', 'design kit', 'all scenes')
AWAY = (120, 600)             # a big NVIDIA model with no reply rests this long (first, second time)
MISSES = {}                   # model -> times it sent nothing since its last answer
QUIET = {}                    # model -> end of its rest after sending nothing
RAW_RUN = []                  # the parallel writers' own run, before code_reel_nvidia.install replaces it


def plain(model):
    return re.sub(r'[^a-z0-9]', '', model.split(':')[0].split('/')[-1].lower())


def rank(url, model):
    """(group, place): 0 NVIDIA big, 1 OpenRouter big, 2 NVIDIA other, 3 OpenRouter other, 4 Groq."""
    if 'groq.com' in url:
        return 4, 0
    nvidia = url == nv.NVIDIA
    for place, pattern in enumerate(NVIDIA_BIG if nvidia else OPENROUTER_BIG):
        if re.search(pattern, plain(model)):
            return (0 if nvidia else 1), place
    return (2 if nvidia else 3), 0


def gone(url, model):
    patterns = NVIDIA_GONE if url == nv.NVIDIA else OPENROUTER_GONE if 'openrouter' in url else ()
    return any(re.search(p, plain(model)) for p in patterns)


def big(url, model):
    return url == nv.NVIDIA and rank(url, model)[0] == 0


def arrange(items, url=0, model=2):
    """Providers in this order, without the retired ones. url and model say where those are in each item."""
    return sorted((p for p in items if not gone(p[url], p[model])), key=lambda p: rank(p[url], p[model]))


def nvidia_models(models):
    return sorted((m for m in models if not gone(nv.NVIDIA, m)), key=lambda m: rank(nv.NVIDIA, m))


def second_look(ag, chosen, working, check):
    """A second start check for the big NVIDIA models that sent nothing in time. Returns every model that answers."""
    left = [m for m in chosen if m not in working and big(nv.NVIDIA, m)]
    found = set(working)
    if left:
        with ThreadPoolExecutor(max_workers=len(left)) as pool:
            results = list(pool.map(lambda m: check((nv.NVIDIA, nv.keys()[0], m, 'text')), left))
        for model, (works, note) in zip(left, results):
            print('[order] second check: %s | %s | %s' % (model, 'OK' if works else 'SKIP', note), flush=True)
            if works:
                found.add(model)
                for key in nv.keys():
                    ag.DEAD.discard((key, model))
    return nvidia_models(m for m in chosen if m in found)


def silent(ag, url, key, model):
    """A model sent nothing. True if it is a big NVIDIA one, which is rested here instead of being written off."""
    if not big(url, model):
        return False
    now = time.time()
    if QUIET.get(model, 0) > now:      # other keys time out together: that counts once
        return True
    MISSES[model] = MISSES.get(model, 0) + 1
    if MISSES[model] > len(AWAY):
        ag.DEAD.update((k, model) for k in nv.keys())
        print('[order] %s sent nothing %d times: dropped' % (model, MISSES[model]), flush=True)
        return True
    rest = AWAY[MISSES[model] - 1]
    QUIET[model] = now + rest
    for k in nv.keys():
        ag.COOL[(k, model)] = max(ag.COOL.get((k, model), 0), now + rest)
    print('[order] %s sent no reply: rests %d seconds' % (model, rest), flush=True)
    return True


def answered(model):
    MISSES.pop(model, None)


def first(base, ag, cr):
    """The older backup paths use the same order. Call before every other install, so that this sorting wins."""
    import code_reel_parallel as par
    RAW_RUN[:] = [par.Writers.run]

    def wrap(run):
        def go(*args):
            before = ag.providers
            ag.providers = lambda: arrange(before(), 1, 3)
            return run(*args)
        return go

    base.direct_2d = wrap(base.direct_2d)
    cr.generate = wrap(cr.generate)


def install(base, ag):
    """Call after code_reel_parallel.install."""
    import code_reel_chain as chain
    import code_reel_parallel as par

    orm = sys.modules.get('code_reel_openrouter')
    if not orm:
        return
    orm.MODELS[:] = [m for _, m in arrange([(orm.URL, m) for m in orm.MODELS], 0, 1)]
    old_run, old_fail, old_open = par.Writers.run, par.Lane.fail, par.Writers.open_lanes
    print('[order] NVIDIA: %s' % ', '.join(nvidia_models(nv.WORKING or [chain.MAIN])), flush=True)
    print('[order] OpenRouter: %s' % ', '.join(orm.MODELS), flush=True)

    def open_lanes(self):
        now = time.time()
        for lane in self.lanes:
            prefer = getattr(lane, 'prefer', None)
            if prefer and not lane.busy:      # the best model that is not resting goes first
                key = lane.key
                lane.models[:] = sorted((m for m in lane.models if (key, m) not in self.ag.DEAD),
                                        key=lambda m: (self.ag.COOL.get((key, m), 0) > now, prefer.index(m)))
        return old_open(self)

    def fail(self, seconds=60, drop=False):
        if 'openrouter' in self.url and seconds == 65 and not drop and len(self.models) > 1:
            self.models.pop(0)               # rate limited: failed tries count against its small daily allowance
            self.faults, self.free_at = 0, time.time() + 3
            return
        if not (self.models and getattr(self, 'prefer', None) and big(self.url, self.model)):
            return old_fail(self, seconds, drop)
        model, now = self.model, time.time()
        quiet = QUIET.get(model, 0) > now
        rested = self.__dict__.setdefault('rested', {})
        if quiet or not drop:
            if not quiet:
                rested[model] = rested.get(model, 0) + seconds
            if rested.get(model, 0) <= WAIT:
                self.free_at = now + 5        # the model itself rests through ag.COOL
                return
        self.models.pop(0)                    # refused, gone, or waited long enough
        self.faults, self.free_at, self.dead = 0, now + 5, not self.models

    def lanes(self, url, models):
        keys = nv.keys() if url == nv.NVIDIA else [k for k in [os.environ.get('OPENROUTER_API_KEY')] if k]
        out = []
        for key in keys:
            alive = [m for m in models if (key, m) not in self.ag.DEAD]
            if alive:
                lane = par.Lane(url, key, alive)
                lane.prefer = list(alive)
                out.append(lane)
        return out

    def run(self, tasks, after=None):
        nvidia = nvidia_models(nv.WORKING or [chain.MAIN])
        tiers = ((nv.NVIDIA, [m for m in nvidia if rank(nv.NVIDIA, m)[0] == 0]),
                 (orm.URL, [m for m in orm.MODELS if rank(orm.URL, m)[0] == 1]),
                 (nv.NVIDIA, [m for m in nvidia if rank(nv.NVIDIA, m)[0] == 2]),
                 (orm.URL, [m for m in orm.MODELS if rank(orm.URL, m)[0] == 3]))
        done = {}
        for url, models in tiers:
            # pieces a model got wrong go to the next one of the same tier, at most three models
            for step in range(min(3, len(models))):
                left = {name: task for name, task in tasks.items() if name not in done}
                if not left or (self.base.UNTIL[0] and time.time() > self.base.UNTIL[0]):
                    return done
                self.lanes = lanes(self, url, models[step:] + models[:step])
                if not self.open_lanes():
                    break
                done.update(RAW_RUN[0](self, left, after))
                if url != nv.NVIDIA or not any(lane.models for lane in self.lanes):
                    break      # OpenRouter is asked once, to save its daily allowance
        return done

    par.Writers.open_lanes, par.Writers.run, par.Lane.fail = open_lanes, run, fail
