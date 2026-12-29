"""One model order and one memory of failures for every writing request of the code reel.

Order: NVIDIA Nemotron 120B (every key), Groq, OpenRouter, then the other NVIDIA models. A model that is missing,
silent or limited is not asked again (NVIDIA and Groq get short waits first, their limits clear within a minute).
Only answered requests count against the request budget. Also adds the scene rules and repairs a missing palette.
"""
import json
import os
import re
import sys
import time

import requests

import code_reel_order as order

MAIN = 'nvidia/nemotron-3.5-super-vl-120b-a12b'
NVIDIA = 'https://integrate.api.nvidia.com/v1/chat/completions'
GROQ = 'https://api.groq.com/openai/v1/chat/completions'
BUDGET = int(os.environ.get('OPENROUTER_MAX_CALLS') or 24)
LIMIT_TRIES = {'nvidia': 3, 'groq': 4, 'openrouter': 1}   # rate limits allowed before a model is dropped
PALETTE = ['#1d2433', '#ef6f53', '#ffd166', '#2a9d8f', '#8ecae6', '#f4f1de']
USED = [0]        # answered requests in this run
LIMITS = {}       # (key, model) -> rate limits seen
BLIND = set()     # (key, model) that cannot take pictures

STATE_RULE = ('\nContinuity: every scene object also has "state": one sentence listing what is true on screen when the '
              'scene starts and what changes in it (which doors or lids are open, what was revealed, who holds what, numbers '
              'so far). Each state follows from the one before. Something opened or revealed stays so in later scenes.')
SCENE_RULES = ('\nRules for every scene:\n- Each scene is a separate function. Declare every variable you use; only the '
               'listed arguments exist. P or a palette is not predefined, write the colors.\n- Draw exactly the state in the '
               'storyboard: what an earlier line opened or revealed is still open and visible.\n- Camera zoom at most 1.1.\n'
               '- Keep labels and numbers inside x 80..1000, y 300..1340, at least 40px, never on a face or on each other.\n'
               '- Characters are Indian, with Indian clothes (kurta, saree, dhoti) where the story allows.')
USES_P = re.compile(r'(?<![\w.$])P\s*[\[.]')
HAS_P = re.compile(r'\b(const|let|var)\s+P\b')


def kind(url):
    return 'nvidia' if url == NVIDIA else 'groq' if url == GROQ else 'openrouter'


def writers(ag, orm):
    """(url, key, model) in the order they are asked."""
    e = os.environ.get
    keys = [e(n) for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3') if e(n)]
    out = [(NVIDIA, k, MAIN) for k in keys]
    if e('GROQ_API_KEY'):
        out += [(GROQ, e('GROQ_API_KEY'), m) for m in (e('GROQ_MODEL') or 'openai/gpt-oss-120b', e('GROQ_MODEL_2')) if m]
    if e('OPENROUTER_API_KEY'):
        out += [(orm.URL, e('OPENROUTER_API_KEY'), m) for m in orm.MODELS]
    others = [m.strip() for m in (e('NVIDIA_TEXT_MODEL') or ','.join(ag.NVIDIA_MODELS)).split(',') if m.strip() != MAIN]
    return out + [(NVIDIA, k, m) for m in others for k in keys]


def drop(ag, models, key=None, model=None):
    for _, k, m in models:
        if (key is None or k == key) and (model is None or m == model):
            ag.DEAD.add((k, m))


def make_ask(base, ag, orm):
    def ask(what, prompt, parse, size, think=True, models=None, images=(), tries=6):
        everyone = order.arrange(writers(ag, orm))
        if images:   # picture review: only models that can see
            everyone = [p for p in everyone if p[2] == MAIN and p[0] == NVIDIA and MAIN in base.REVIEWERS]
            if os.environ.get('OPENROUTER_API_KEY'):
                everyone += [(orm.URL, os.environ['OPENROUTER_API_KEY'], m) for m in models or []]
        if what == 'storyboard':
            prompt += STATE_RULE
        elif what.startswith(('scenes', 'repair', 'all scenes')):
            prompt += SCENE_RULES
        note, errors, answered, rejected, waited = '', [], 0, {}, 0.0
        sizes, held = {}, 0.0
        while answered < tries:
            if USED[0] >= BUDGET:
                raise SystemExit('request budget used up (%d) at %s' % (BUDGET, what))
            if base.UNTIL[0] and time.time() > base.UNTIL[0]:
                raise SystemExit('out of time at %s' % what)
            alive = []
            for url, key, model in everyone:
                pair = (key, model)
                if pair in ag.DEAD or rejected.get(pair, 0) >= 2 or (images and pair in BLIND):
                    continue
                if url == GROQ and (images or len(prompt) // 3 > 5300):   # Groq allows 8000 tokens a minute
                    continue
                alive.append((url, key, model))
            if not alive:
                break
            ready = [p for p in alive if ag.COOL.get((p[1], p[2]), 0) <= time.time()]
            # the steps everything else is built on wait for NVIDIA's big models instead of moving down
            first = [p for p in alive if order.big(p[0], p[2])] if what in order.WAIT_STEPS else []
            if first and held < order.WAIT:
                if not any(p in ready for p in first):
                    wait = max(1.0, min(ag.COOL[(p[1], p[2])] for p in first) - time.time() + 1)
                    if held + wait > order.WAIT:
                        held = order.WAIT
                        continue
                    print('[chain] waiting %d seconds for NVIDIA' % wait, flush=True)
                    time.sleep(wait)
                    held += wait
                    continue
                ready = [p for p in ready if p in first]
            if not ready:
                wait = min(ag.COOL[(p[1], p[2])] for p in alive) - time.time() + 1
                if waited + wait > 240:
                    break
                print('[chain] waiting %d seconds for a rate limit' % wait, flush=True)
                time.sleep(max(0.0, wait))
                waited += wait
                continue
            url, key, model = ready[0]
            pair, host = (key, model), kind(url)
            room = sizes.get(pair) or min(size, 32000)
            if host == 'groq':
                room = min(size, max(2500, 7800 - len(prompt + note) // 3))
            text = prompt + note
            content = [{'type': 'text', 'text': text}] + [{'type': 'image_url', 'image_url': {'url': u}}
                                                          for u in images] if images else text
            body = {'model': model, 'temperature': 0.7, 'max_tokens': room, 'messages': [{'role': 'user', 'content': content}]}
            if host == 'openrouter':
                time.sleep(max(0.0, orm.LAST_CALL[0] + orm.GAP - time.time()))
                orm.LAST_CALL[0] = time.time()
                if think:
                    body['reasoning'] = {'effort': 'high'}
            elif host == 'groq' and 'gpt-oss' in model:
                body['reasoning_effort'] = 'medium'
            print('[chain] %s | %s %s' % (what, host, model), flush=True)
            try:
                r, answer = base.stream(url, key, body)
                code = r.status_code
                if code >= 400:
                    errors.append('%s: HTTP %s %s' % (model, code, r.text[:160]))
                    print('[chain]', errors[-1], flush=True)
                    if code in (401, 402):
                        drop(ag, everyone, key=key)
                    elif code == 429:
                        LIMITS[pair] = LIMITS.get(pair, 0) + 1
                        if ag.DAILY.search(r.text):
                            drop(ag, everyone, key=key, model=None if host == 'openrouter' else model)
                        elif LIMITS[pair] >= LIMIT_TRIES[host] and not order.big(url, model):
                            ag.DEAD.add(pair)
                        else:
                            try:
                                pause = float(r.headers.get('retry-after') or 30)
                            except ValueError:
                                pause = 30.0
                            ag.COOL[pair] = max(ag.COOL.get(pair, 0), time.time() + min(max(pause, 5), 90) + 1)
                    elif code == 404 and images:
                        BLIND.add(pair)
                    elif code in (404, 410):
                        drop(ag, everyone, model=model)
                    elif code == 400 and room > 16000:
                        sizes[pair] = 16000            # this host allows a shorter answer
                    elif code >= 500:
                        rejected[pair] = rejected.get(pair, 0) + 1
                        ag.COOL[pair] = time.time() + 60
                    else:
                        rejected[pair] = 2             # this request does not work here
                    continue
                answered += 1
                USED[0] += 1
                result = parse(answer.split('</think>')[-1])
                print('[chain] accepted: %s | %s | %d characters' % (what, model, len(answer)), flush=True)
                if what == 'storyboard' and isinstance(result.get('palette'), list):
                    PALETTE[:] = [str(c) for c in result['palette']] or PALETTE
                return result
            except ValueError as ex:                   # a bad answer
                for _, k, m in everyone:     # counts on every key: after two bad answers the next model is asked
                    if m == model:
                        rejected[(k, m)] = rejected.get((k, m), 0) + 1
                errors.append('%s: %s' % (model, str(ex)[:300]))
                print('[chain] rejected:', errors[-1], flush=True)
                note = '\n\nThe last answer was rejected: %s. Fix that and give the full answer again.' % str(ex)[:300]
            except Exception as ex:  # noqa            # silent or broken: do not wait for it again
                errors.append('%s: %s' % (model, str(ex)[:200]))
                print('[chain] no reply:', errors[-1], flush=True)
                if order.big(url, model):
                    # no reply: already rested by code_reel_guard. 'skipped' while not resting: it is written off
                    if not isinstance(ex, requests.RequestException) or (
                            str(ex).startswith('skipped') and ag.COOL.get(pair, 0) <= time.time()):
                        rejected[pair] = rejected.get(pair, 0) + 1
                    continue
                if host == 'groq':
                    rejected[pair] = rejected.get(pair, 0) + 1
                    ag.COOL[pair] = time.time() + 20
                else:
                    ag.DEAD.add(pair)
                    if host == 'nvidia' and re.search('no output|timed out', str(ex)):
                        drop(ag, everyone, model=model)   # a silent model is not waited for again on the other keys
        raise SystemExit('failed at %s: %s' % (what, ' | '.join(errors[-3:])))
    return ask


def with_palette(cr):
    plain = cr.check_code

    def check_code(browser, kit=None):
        run = plain(browser, kit)

        def check(d):
            code = cr.clean(d.get('code'))
            if kit is not None and USES_P.search(code) and not HAS_P.search(code):
                d = dict(d, code='const P=%s;\n%s' % (json.dumps(PALETTE), code))
            return run(d)
        return check
    cr.check_code = check_code


def new_order(base, ag, run):
    """The small-request backup path uses the same order: 120B, Groq, OpenRouter, other NVIDIA."""
    def go(*args):
        before = ag.providers

        def providers():
            def rank(p):
                if p[3] == MAIN:
                    return 0
                return 1 if p[0].startswith('groq') else 2 if p[0] == 'openrouter' else 3
            return sorted(before(), key=rank)

        ag.providers = providers
        return run(*args)
    return go


def install(base, ag, cr):
    orm = sys.modules.get('code_reel_openrouter')
    if orm:
        ask = make_ask(base, ag, orm)
        orm.ask_or = lambda what, prompt, parse, size: ask(what, prompt, parse, size, tries=4)
        studio = sys.modules.get('__main__')
        if hasattr(studio, 'with_backup'):
            studio.ask = ask
    with_palette(cr)
    base.direct_2d = new_order(base, ag, base.direct_2d)
    cr.generate = new_order(base, ag, cr.generate)
