#!/usr/bin/env python3
"""Text stage of the auto reels: the package and the English caption words, with the free models in the code reels'
order: the NVIDIA models of code_reel_nvidia.ORDER that answer a start check (on every key), then Groq, then
OpenRouter. As there, two bad answers move a step on to the next model, and a silent model is dropped on all keys.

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

PROBE = 90
OPENROUTER = 'https://openrouter.ai/api/v1/chat/completions'
STEPS = (('You plan short', 'topic brief'), ('Write a Hindi short video script', 'script'),
         ('You are a strict editor', 'script review'), ('You are the visual director', 'visual plan'),
         ('Topic: ', 'picture plan'), ('You check picture plans', 'picture check'), ('These words come from', 'caption words'))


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
    """Puts the order and the two-bad-answers rule around auto_generate."""
    plain_providers, plain_ask, plain_complete = ag.providers, ag.ask, ag.complete
    model, bad, benched = [''], {}, set()

    def providers():
        out = [('nvidia-key%d' % (n + 1), nv.NVIDIA, k, m) for m in models for n, k in enumerate(nv.keys())]
        out += [p for p in plain_providers() if p[0].startswith('groq')]
        key = os.environ.get('OPENROUTER_API_KEY')
        if key:
            names = [m.strip() for m in os.environ.get('OPENROUTER_MODELS', '').split(',') if m.strip()]
            names.append(os.environ.get('OPENROUTER_MODEL') or 'openrouter/free')
            out += [('openrouter', OPENROUTER, key, m) for m in dict.fromkeys(names)]
        return out

    def rejected():
        bad[model[0]] = bad.get(model[0], 0) + 1
        if bad[model[0]] == 2:   # on every key, for this step only
            for p in providers():
                if p[3] == model[0] and (p[2], p[3]) not in ag.DEAD:
                    ag.DEAD.add((p[2], p[3]))
                    benched.add((p[2], p[3]))

    def complete(url, key, body):
        model[0] = body['model']
        r, text = plain_complete(url, key, body)
        if r.status_code < 400:
            answer = text.split('</think>')[-1]
            try:
                json.loads(answer[answer.index('{'):answer.rindex('}') + 1])
            except ValueError as ex:
                debug.judged(False, 'not readable JSON: %s' % ex)
                rejected()
        return r, text

    def ask(prompt, check, size, avoid=None):
        step = next((name for start, name in STEPS if prompt.startswith(start)), 'other')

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
            ag.DEAD.difference_update(benched)
            benched.clear()
            bad.clear()

    ag.providers, ag.ask, ag.complete = providers, ask, complete


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    out = ap.parse_args().out
    debug.start()
    models = nvidia_models() or list(nv.KNOWN)
    print('[auto] order: NVIDIA %s, then Groq, then OpenRouter' % ', '.join(models), flush=True)
    install(models)
    writer.generate(out)
    caption_english.add(out)


if __name__ == '__main__':
    main()
