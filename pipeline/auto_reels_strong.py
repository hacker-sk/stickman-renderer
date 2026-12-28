#!/usr/bin/env python3
"""Auto and story reels only (the code video reels do not use this file): one script step, led by the big models.

install() runs after auto_reels_text.install() and changes three things.
  Order: NVIDIA's big models (GLM 5.3, Nemotron 3.5 Super, the others), OpenRouter's big models, then the rest of
    NVIDIA, the rest of OpenRouter and Groq. In the creative steps a rate limit is waited out on NVIDIA's big models first.
  Writing: one script call replaces the drafts, judges and editor. The fact check runs first and the writer gets its findings.
  Empty replies: the big models get more answer room, Nemotron thinks less in checks and after a cut-off.
"""
import json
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
NVIDIA_BIG = (r'^glm53$', r'nemotron35super', r'^glm53flash', r'kimik3', r'step5', r'inkling.*small', r'nemotron3ultra',
              r'minimaxm3', r'deepseekv41')
OPENROUTER_BIG = (r'^glm53$', r'intellect4', r'nemotron35super', r'nemotron3ultra')
ROOM = 32000          # answer limit of the big models, so that thinking cannot use all of it
PATIENCE = 40 * 60    # after this long the run stops waiting for NVIDIA's big models, to stay inside the job's time limit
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


def glm_answers():
    """The same start check the other NVIDIA models get."""
    import auto_reels_text as text
    works, note = False, 'no key'
    for key in nv.keys():
        works, note = text.probe(nv.NVIDIA, key, NVIDIA_GLM)
        if note not in ('HTTP 401', 'HTTP 403'):
            break
    print('[auto] model check: %s | %s | %s' % (NVIDIA_GLM, 'OK' if works else 'SKIP', note), flush=True)
    return works


def install(steps):
    base_providers, base_ask, base_complete = ag.providers, ag.ask, ag.complete
    base_bench, base_check_story = ag.bench, ag.check_story
    local = writer.LANE
    started = time.time()
    glm = glm_answers()
    ag.TOTAL_LIMIT = 900   # a long answer must not get a big model dropped for the run
    ag.MAX_WAIT = 600

    def providers():
        out = base_providers()
        if glm and NVIDIA_GLM not in getattr(local, 'skip', ()):
            keys = nv.keys()
            n = getattr(local, 'n', 0) % max(1, len(keys))
            out = ([('nvidia-key%d' % (keys.index(k) + 1), nv.NVIDIA, k, NVIDIA_GLM) for k in keys[n:] + keys[:n]]
                   + [p for p in out if not (p[1] == nv.NVIDIA and p[3] == NVIDIA_GLM)])
        groups = getattr(local, 'groups', None)   # None for all
        return sorted((p for p in out if groups is None or rank(p)[0] in groups), key=rank)

    def bench(key=None, model=None, seconds=None):
        # NVIDIA's rate limit cools the whole key. For any model but Nemotron only that model is cooled, so that a busy
        # GLM cannot keep Nemotron from getting its turn.
        if seconds and key and model is None and 'nemotron-3.5-super' not in getattr(local, 'model', ''):
            model = getattr(local, 'model', None) or None
        groups, skip = getattr(local, 'groups', None), getattr(local, 'skip', set())
        local.groups, local.skip = None, set()   # what is cooled is not limited to this step's models
        try:
            base_bench(key, model, seconds)
        finally:
            local.groups, local.skip = groups, skip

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
        start = time.time()
        try:
            r, text = base_complete(url, key, sent)
        except requests.RequestException as ex:
            if not big or time.time() - start > 120:
                raise   # the usual rule: the model is set aside
            print('[auto] %s gave no reply, trying it once more | %s' % (model, str(ex)[:120]), flush=True)
            time.sleep(10)
            r, text = base_complete(url, key, sent)
        if r.status_code == 400 and sent != body:   # the bigger limit or the setting was refused
            r, text = base_complete(url, key, body)
        if service == 'openrouter' and r.status_code == 429:
            # failed tries count against its small daily limit: one try per model in a step
            local.skip = getattr(local, 'skip', set()) | {model}
        if r.status_code < 400 and getattr(r, 'stopped', '') == 'length':
            cut.add(model)
        return r, text

    def ask(prompt, check, size, avoid=None):
        step = next((name for start, name in steps if prompt.startswith(start)), 'other')
        local.step, local.cut, local.groups = step, set(), None
        patient = step in CREATIVE and time.time() - started < PATIENCE
        if step in BIG_ONLY and not patient:
            raise SystemExit('no time left for the ' + step)
        if patient:
            local.groups = (0,)
        local.tries = 3 if patient else 2   # bad answers before a model is left
        try:
            try:
                return base_ask(prompt, check, size, avoid)
            except SystemExit:
                if not patient:
                    raise
                print("[auto] NVIDIA's big models did not answer the %s, trying the next ones" % step, flush=True)
                local.groups, local.tries = (1,) if step in BIG_ONLY else (1, 2, 3, 4), 2
                return base_ask(prompt, check, size, avoid)
        finally:
            local.groups = None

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
