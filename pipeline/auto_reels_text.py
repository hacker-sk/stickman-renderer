#!/usr/bin/env python3
"""Text stage of the auto reels: the package and the English caption words, with free models: the NVIDIA models of
code_reel_nvidia.ORDER that answer a start check (on every key), then Groq, then OpenRouter; auto_reels_strong.py then
puts the strong models first. As in the code reels, bad answers move a step on to the next model, and a silent model is
dropped on all keys. Steps that do not depend on each other run at the same time, each starting on its own NVIDIA key.

  python pipeline/auto_reels_text.py --out /tmp/package.json
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_generate as ag  # noqa: E402
import auto_reels_debug as debug  # noqa: E402
import auto_reels_writer as writer  # noqa: E402
import caption_english  # noqa: E402
import code_reel_nvidia as nv  # noqa: E402

PROBE = 30   # working models answer the check in about a second
CAPTION_ROOM = 6000   # reasoning models used up 4000 tokens on thinking and sent no answer
OPENROUTER = 'https://openrouter.ai/api/v1/chat/completions'
STEPS = (('You plan short', 'topic brief'), ('You check facts', 'fact check'), ('Write a Hindi short video script', 'script'),
         ('You are a strict editor', 'script review'), ('You are the visual director', 'visual plan'),
         ('Topic: ', 'picture plan'), ('You check picture plans', 'picture check'), ('These words come from', 'caption words'),
         ('You judge Hindi', 'judge'))
# auto_generate.check_shots refuses a picture over 1950 characters. With the long account art style that could fail a run,
# so the character looks and the shot fields are cut to these sizes before it counts them.
LOOK_MAX = 200
FIELD_MAX = {'framing': 110, 'action': 280, 'setting': 240, 'light': 120, 'mood': 60}


def capped(check_shots):
    def build(count, looks, style):
        check = check_shots(count, {k: str(v)[:LOOK_MAX] for k, v in looks.items()}, style)

        def go(d):
            shots = []
            for s in d.get('shots') or []:
                if isinstance(s, dict):
                    who = s.get('who') if isinstance(s.get('who'), list) else [s.get('who')]
                    s = dict(s, **{k: str(s.get(k) or '')[:n] for k, n in FIELD_MAX.items()},
                             who=list(dict.fromkeys(i for i in who if isinstance(i, str)))[:3])
                shots.append(s)
            return check(dict(d, shots=shots))
        return go
    return build


def probe(url, key, model):
    """(works, note), as in code_reel_probe.py. A rate limit does not count as broken."""
    start = time.time()
    try:
        with requests.post(url, headers={'Authorization': 'Bearer ' + key}, timeout=PROBE, stream=True,
                           json={'model': model, 'max_tokens': 64, 'stream': True,
                                 'messages': [{'role': 'user', 'content': 'Say ready.'}]}) as r:
            if r.status_code == 429:
                return True, 'rate limited now, kept'
            if r.status_code >= 400:
                return False, 'HTTP %s' % r.status_code
            for line in r.iter_lines():
                if line.startswith(b'data:') and line[5:].strip() != b'[DONE]':
                    data = json.loads(line[5:].strip())
                    if data.get('error'):
                        return False, str(data['error'])[:150]
                    if data.get('choices'):
                        return True, 'answered in %.0f s' % (time.time() - start)
                if time.time() - start > PROBE:
                    break
        return False, 'no output'
    except Exception as ex:  # noqa
        return False, str(ex)[:150]


def nvidia_models():
    keys, chosen = nv.keys(), nv.candidates()

    def check(model):
        for key in keys:
            works, note = probe(nv.NVIDIA, key, model)
            if note not in ('HTTP 401', 'HTTP 403'):   # a refused key says nothing about the model
                break
        print('[auto] model check: %s | %s | %s' % (model, 'OK' if works else 'SKIP', note), flush=True)
        return works

    if not chosen:
        return []
    with ThreadPoolExecutor(max_workers=len(chosen)) as pool:
        works = list(pool.map(check, chosen))
    return [m for m, ok in zip(chosen, works) if ok]


def install(models):
    """Puts the order and the bad-answers rule around auto_generate. What a step remembers is kept per thread."""
    plain_providers, plain_ask, plain_complete = ag.providers, ag.ask, ag.complete
    local = writer.LANE

    def providers():
        keys = nv.keys()
        n = getattr(local, 'n', 0) % max(1, len(keys))
        shift = getattr(local, 'shift', 0) % max(1, len(models))
        out = [('nvidia-key%d' % (keys.index(k) + 1), nv.NVIDIA, k, m)
               for m in models[shift:] + models[:shift] for k in keys[n:] + keys[:n]]
        out += [p for p in plain_providers() if p[0].startswith('groq')]
        key = os.environ.get('OPENROUTER_API_KEY')
        if key:
            names = [m.strip() for m in os.environ.get('OPENROUTER_MODELS', '').split(',') if m.strip()]
            names.append(os.environ.get('OPENROUTER_MODEL') or 'openrouter/free')
            out += [('openrouter', OPENROUTER, key, m) for m in dict.fromkeys(names)]
        skip = getattr(local, 'skip', ())
        return [p for p in out if p[3] not in skip]

    def rejected():
        local.bad[local.model] = local.bad.get(local.model, 0) + 1
        if local.bad[local.model] == getattr(local, 'tries', 2):   # on every key, for this step only
            local.skip.add(local.model)

    def complete(url, key, body):
        local.model = body['model']
        r, text = plain_complete(url, key, body)
        if r.status_code < 400:
            try:
                ag.read_json(text, getattr(r, 'stopped', ''))   # the same reading as auto_generate.ask
            except ValueError as ex:
                debug.judged(False, 'not readable JSON: %s' % ex)
                rejected()
        return r, text

    def ask(prompt, check, size, avoid=None):
        step = next((name for start, name in STEPS if prompt.startswith(start)), 'other')
        if step == 'caption words':
            size = max(size, CAPTION_ROOM)
        local.bad, local.skip = {}, set()

        def checked(data):
            try:
                result = check(data)
            except Exception as ex:
                debug.judged(False, '%s: %s' % (step, ex))
                rejected()
                raise
            debug.judged(True, step)
            return result

        print('[auto] step:', step, flush=True)
        try:
            return plain_ask(prompt, checked, size, avoid)
        finally:
            local.skip = set()

    ag.providers, ag.ask, ag.complete = providers, ask, complete
    ag.check_shots = capped(ag.check_shots)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    out = ap.parse_args().out
    debug.start()
    models = nvidia_models() or list(nv.KNOWN)
    print('[auto] NVIDIA models that answered: %s (%d key(s)); strong models go first' % (', '.join(models), len(nv.keys())),
          flush=True)
    install(models)
    import auto_reels_strong
    auto_reels_strong.install(STEPS)
    writer.generate(out)
    caption_english.add(out)


if __name__ == '__main__':
    main()
