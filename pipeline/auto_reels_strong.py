#!/usr/bin/env python3
"""Auto and story reels only (the code video reels do not use this file): one script step, led by the big models.

install() runs after auto_reels_text.install() and changes three things.
  Order: NVIDIA's big models (Nemotron 3.5 Super, GLM 5.3 Flash, GLM 5.3, the others), OpenRouter's big models, then the
    rest of NVIDIA, the rest of OpenRouter and Groq. Models that fail the start check go last. Every step waits for
    NVIDIA's big models first, and one that sends no reply is left alone for a while, not for the whole run.
  Writing: one script call replaces the drafts, judges and editor. The fact check runs first and the writer gets its findings.
  Empty replies: the big models get more answer room, Nemotron thinks less in checks and after a cut-off.
"""
import json
import os
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor

import requests

import auto_generate as ag
import auto_reels_writer as writer
import code_reel_nvidia as nv

CREATIVE = ('topic brief', 'script', 'visual plan', 'picture plan', 'picture check')
CHECKS = ('fact check', 'picture check', 'caption words')
BIG_ONLY = ('picture check',)      # a small model rewriting a big model's plans can spoil them: skip the check instead
NVIDIA_GLM = 'z-ai/glm-5.3'   # on build.nvidia.com; the code reels' list only looks for the Flash version
# the big models of each service, best first, matched on the model name with only its letters and digits
NVIDIA_BIG = (r'nemotron35super', r'^glm53flash', r'^glm53$', r'kimik3', r'step5', r'inkling.*small', r'nemotron3ultra',
              r'minimaxm3', r'deepseekv41')
OPENROUTER_BIG = (r'^glm53$', r'intellect4', r'nemotron35super', r'nemotron3ultra')
OPENROUTER_KEY = 'https://openrouter.ai/api/v1/key'
ROOM = 32000          # answer limit of the big models, so that thinking cannot use all of it
PATIENCE = 40 * 60    # after this long the run stops waiting long for busy models, to stay inside the job's time limit
PATIENT_WAIT, SHORT_WAIT = 600, 60   # most seconds a request sleeps on rate limits, before and after PATIENCE
SILENCE = 180         # seconds with no data before a request is given up (75 in the shorts)
START_WAIT = 90       # seconds a model gets to answer a start check here
AWAY = (120, 600)     # a big NVIDIA model with no reply is left this long (first, second time), the third time for good
MAX_WORDS, HARD_WORDS = 12, 15   # over 12 words is sent back once, after that up to 15 passes


def plain_name(model):
    return re.sub(r'[^a-z0-9]', '', model.split(':')[0].split('/')[-1].lower())


def rank(provider):
    """(group, place in it). 0 NVIDIA's big models, 1 OpenRouter's big, 2 NVIDIA's others, 3 OpenRouter's others, 4 Groq."""
    service, model = provider[0].split('-')[0], provider[3]
    if service == 'groq':
        return 4, 0
    nvidia = service == 'nvidia'
    for place, pattern in enumerate(NVIDIA_BIG if nvidia else OPENROUTER_BIG):
        if re.search(pattern, plain_name(model)):
            return (0 if nvidia else 1), place
    return (2 if nvidia else 3), 0


def second_look(working):
    """NVIDIA's big models that the first check did not pass, and the full GLM 5.3, which it never asks about."""
    import auto_reels_text as text
    left = [m for m in dict.fromkeys([NVIDIA_GLM] + nv.candidates())
            if m not in working and rank(('nvidia', '', '', m))[0] == 0]

    def check(model):
        works, note = False, 'no key'
        for key in nv.keys():
            works, note = text.probe(nv.NVIDIA, key, model)
            if note not in ('HTTP 401', 'HTTP 403'):
                break
        print('[auto] model check: %s | %s | %s' % (model, 'OK' if works else 'SKIP', note), flush=True)
        return works

    with ThreadPoolExecutor(max_workers=max(1, len(left))) as pool:
        return [m for m, ok in zip(left, pool.map(check, left)) if ok]


def free_limit():
    """The OpenRouter account's free requests a day (50, or 1000 once credits were bought), 0 if it cannot be read.
    Reading it uses none of them."""
    try:
        r = requests.get(OPENROUTER_KEY, headers={'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY']}, timeout=30)
        return int(r.json()['data']['free_model_daily_requests']['limit'])
    except Exception:  # noqa
        return 0


def silent_ones(providers):
    """The Groq and OpenRouter models that fail the start check, as (url, model). A rate limit is not a failure."""
    import auto_reels_text as text
    todo = {}
    for _, url, key, model in providers:
        if url != nv.NVIDIA:
            todo.setdefault((url, model), key)
    if any(url == text.OPENROUTER for url, _ in todo) and free_limit() < 1000:
        print('[auto] OpenRouter is not checked at the start (small daily allowance): its models are judged as they are used',
              flush=True)
        todo = {k: v for k, v in todo.items() if k[0] != text.OPENROUTER}

    def check(item):
        (url, model), key = item
        works, note = text.probe(url, key, model)
        print('[auto] model check: %s | %s | %s' % (model, 'OK' if works else 'LAST', note), flush=True)
        return None if works else (url, model)

    with ThreadPoolExecutor(max_workers=max(1, len(todo))) as pool:
        return {x for x in pool.map(check, todo.items()) if x}


def start_checks(providers):
    """(more big NVIDIA models that answer after all, Groq and OpenRouter models that do not answer)."""
    import auto_reels_text as text
    before, text.PROBE = text.PROBE, START_WAIT
    try:
        return second_look({p[3] for p in providers if p[1] == nv.NVIDIA}), silent_ones(providers)
    finally:
        text.PROBE = before


def install(steps):
    base_providers, base_ask, base_complete = ag.providers, ag.ask, ag.complete
    base_bench, base_check_story = ag.bench, ag.check_story
    local = writer.LANE
    extra, down = start_checks(base_providers())
    misses = {}   # big NVIDIA model -> requests in a row that got no reply
    started = time.time()
    ag.TOTAL_LIMIT = 900   # a long answer must not get a big model dropped for the run
    ag.IDLE_LIMIT = SILENCE

    def place(provider):
        return (5, 0) if (provider[1], provider[3]) in down else rank(provider)

    def providers():
        out = base_providers()
        skip, spent = getattr(local, 'skip', ()), getattr(local, 'spent', ())
        keys = nv.keys()
        n = getattr(local, 'n', 0) % max(1, len(keys))
        out += [('nvidia-key%d' % (keys.index(k) + 1), nv.NVIDIA, k, m)
                for m in extra if m not in skip for k in keys[n:] + keys[:n]]
        groups = getattr(local, 'groups', None)   # None for all
        hung = getattr(local, 'quiet', 0) >= 3    # three silent requests in this step: go past NVIDIA's big models
        return sorted((p for p in out if p[3] not in spent and not (hung and place(p)[0] == 0)
                       and (groups is None or place(p)[0] in groups)), key=place)

    def bench(key=None, model=None, seconds=None):
        groups, skip = getattr(local, 'groups', None), getattr(local, 'skip', set())
        spent, quiet = getattr(local, 'spent', set()), getattr(local, 'quiet', 0)
        if seconds and key and model is None:
            # an NVIDIA rate limit: cool this model only, so that the next big model still gets its turn on the key
            model = getattr(local, 'model', None) or None
        elif seconds is None and key is None and model and model == getattr(local, 'silent', None):
            local.silent, quiet = None, quiet + 1
            misses[model] = misses.get(model, 0) + 1
            if misses[model] <= len(AWAY):
                seconds, skip = AWAY[misses[model] - 1], skip | {model}
            print('[auto] %s sent no reply, %s' % (model, 'left for %d seconds' % seconds if seconds else 'dropped'),
                  flush=True)
        local.groups, local.skip, local.spent, local.quiet = None, set(), set(), 0   # what is set aside covers every step
        try:
            base_bench(key, model, seconds)
        finally:
            local.groups, local.skip, local.spent, local.quiet = groups, skip, spent, quiet

    def complete(url, key, body):
        model, step = body['model'], getattr(local, 'step', '')
        cut = getattr(local, 'cut', set())
        service = 'nvidia' if url == nv.NVIDIA else 'groq' if 'groq.com' in url else 'openrouter'
        big = rank((service, url, key, model))[0] <= 1
        sent = dict(body)
        if big:
            sent['max_tokens'] = max(body['max_tokens'], ROOM)
        if service == 'nvidia' and 'nemotron-3.5-super' in model and (step in CHECKS or model in cut):
            sent['reasoning_effort'] = 'low'
        local.silent = None
        start = time.time()
        try:
            try:
                r, text = base_complete(url, key, sent)
            except requests.RequestException as ex:
                if not big or time.time() - start > 120:
                    raise
                print('[auto] %s gave no reply, trying it once more | %s' % (model, str(ex)[:120]), flush=True)
                time.sleep(10)
                r, text = base_complete(url, key, sent)
        except requests.RequestException:
            if rank((service, url, key, model))[0] == 0:
                local.silent = model   # it passed the start check: bench() leaves it for a while only
            raise
        if r.status_code == 400 and sent != body:   # the bigger limit or the setting was refused
            r, text = base_complete(url, key, body)
        if r.status_code < 400:
            misses.pop(model, None)
            down.discard((url, model))
        elif service != 'nvidia' and r.status_code != 429:
            down.add((url, model))   # remembered for this run: the others go first
        if service == 'openrouter' and r.status_code == 429:
            # failed tries count against its small daily limit: one try per model in a step
            local.skip = getattr(local, 'skip', set()) | {model}
        if r.status_code < 400 and getattr(r, 'stopped', '') == 'length':
            cut.add(model)
        return r, text

    def ask(prompt, check, size, avoid=None):
        step = next((name for start, name in steps if prompt.startswith(start)), 'other')
        patient = time.time() - started < PATIENCE
        local.step, local.cut, local.spent, local.quiet = step, set(), set(), 0
        # every step starts with NVIDIA's big models alone; late in the run it no longer waits for them
        local.groups = (0,) if patient else (0, 1) if step in BIG_ONLY else None
        local.tries = 3 if patient and step in CREATIVE else 2   # bad answers before a model is left
        ag.MAX_WAIT = PATIENT_WAIT if patient else SHORT_WAIT
        try:
            try:
                return base_ask(prompt, check, size, avoid)
            except SystemExit:
                if not patient:
                    raise
                print("[auto] NVIDIA's big models did not do the %s, adding the next ones" % step, flush=True)
                # they stay in the list, except those whose answers were refused
                local.spent = {m for m, n in getattr(local, 'bad', {}).items() if n >= local.tries}
                local.groups, local.tries = (0, 1) if step in BIG_ONLY else None, 2
                return base_ask(prompt, check, size, avoid)
        finally:
            local.groups, local.spent, local.quiet = None, set(), 0

    def check_story(gemini):
        plain, asked = base_check_story(gemini), []

        def check(d):
            d = plain(d)
            limit = HARD_WORDS if asked else MAX_WORDS
            long = ['line %d has %d words' % (n, len(x.split())) for n, x in enumerate(d['lines'], 1)
                    if len(x.split()) > limit]
            if long:
                asked.append(True)
                raise ValueError('every line must be 5 to 12 words: ' + ', '.join(long[:6]))
            return d
        return check

    ag.providers, ag.ask, ag.complete = providers, ask, complete
    ag.bench, ag.check_story = bench, check_story
    writer.generate = generate


def generate(out_path):
    """writer.generate with one script step: idea -> fact check -> script -> pictures."""
    cfg = ag.load(ag.CONFIG, {})
    ag.show_models()
    genre = random.choice(cfg['genres'])
    history = ag.load(ag.HISTORY, [])
    used = [h.get('title', '') for h in history][-30:]
    recent = [h['format'] for h in history if h.get('format')][-8:]
    gemini = cfg.get('image_mode') == 'gemini_paid'
    brief = writer.first(lambda: writer.make_brief(genre, used, recent))
    if brief:
        with ThreadPoolExecutor(max_workers=1) as side:   # its own thread: check_facts moves that thread to another key
            doubts = side.submit(writer.check_facts, brief).result()
        for d in doubts:
            print('[auto] fact doubted:', str(d['fact'])[:120], '|', str(d['problem'])[:160], flush=True)
        if doubts:
            brief = dict(brief, problems_a_reviewer_found_fix_them=doubts)
    story = writer.write_script(genre, used, recent, brief, gemini)
    story['characters'] = writer.plain_looks(story['characters'])
    plan = writer.first(lambda: writer.visual_plan(story))
    images = writer.pictures(story, plan, cfg['art_style'])
    mood = str(story.get('mood') or '').lower()
    pkg = {'format': str(story.get('format') or '').split(':')[0], 'title': story['title'], 'description': story['description'],
           'hook': story['hook'], 'mood': mood if mood in ag.MOODS else 'emotional', 'voice_style': story['voice_style'],
           'art_style': 'auto reel', 'bgm': False, 'image_mode': cfg.get('image_mode') or 'cloudflare', 'allow_latin': True,
           'scenes': [{'narration': n, 'image': i} for n, i in zip(story['lines'], images)]}
    if pkg['image_mode'] == 'gemini_paid':
        pkg.update({'gemini_grid': 9, 'gemini_ratio': '1:1', 'gemini_mode': 'now'})
    from pipeline import package
    raw = json.dumps(pkg, ensure_ascii=False)
    package.parse(raw)   # same checks as the main shorts
    with open(out_path, 'w', encoding='utf-8') as fh:
        fh.write(raw)
    print('[auto] package ready:', genre, '|', pkg['title'])
