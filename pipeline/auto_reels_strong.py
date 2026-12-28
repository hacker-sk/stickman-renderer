#!/usr/bin/env python3
"""Auto and story reels only (the code video reels do not use this file): one script step, led by the strong models.

install() runs after auto_reels_text.install() and changes three things.
  Order: GLM 5.3 (OpenRouter), Nemotron 3.5 Super (NVIDIA, then OpenRouter), the other big models, then the rest.
    In the creative steps a rate limit is waited out on the strong models before any other model is used.
  Writing: one script call replaces the drafts, judges and editor. The fact check runs first and the writer gets its findings.
  Empty replies: the strong models get more answer room, Nemotron thinks less in checks and after a cut-off.
"""
import json
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor

import requests

import auto_generate as ag
import auto_reels_writer as writer

CREATIVE = ('topic brief', 'script', 'visual plan', 'picture plan', 'picture check')
CHECKS = ('fact check', 'picture check', 'caption words')
STRONG_ONLY = ('picture check',)   # a small model rewriting a strong model's plans can spoil them: skip the check instead
OTHER_BIG = (('glm53flash',), ('intellect4',), ('inkling', 'small'), ('nemotron3ultra',), ('kimik3',), ('step5',),
             ('deepseek',), ('minimaxm3',), ('gptoss120b',))
ROOM = 32000          # answer limit of the strong models, so that thinking cannot use all of it
PATIENCE = 40 * 60    # after this long the run stops waiting for the strong models, to stay inside the job's time limit
MAX_WORDS, HARD_WORDS = 12, 15   # over 12 words is sent back once, after that up to 15 passes


def rank(provider, creative=True):
    """(tier, place in the tier). Tier 0 is strong, 1 the other big models, 2 the rest."""
    name, model = provider[0], provider[3]
    base = model.split(':')[0]
    plain = re.sub(r'[^a-z0-9]', '', base.split('/')[-1].lower())
    if base == 'z-ai/glm-5.3':
        return 0, 0 if creative else 3   # checks do not spend its small free daily quota first
    if 'nemotron35super' in plain:
        return 0, 1 if name.startswith('nvidia') else 2
    for n, parts in enumerate(OTHER_BIG):
        if all(p in plain for p in parts):
            return 1, n
    return 2, 0


def strong(model):
    return rank(('', '', '', model))[0] == 0


def install(steps):
    base_providers, base_ask, base_complete = ag.providers, ag.ask, ag.complete
    base_bench, base_check_story = ag.bench, ag.check_story
    local = writer.LANE
    started = time.time()
    ag.TOTAL_LIMIT = 900   # a long answer must not get the strong model dropped for the run
    ag.MAX_WAIT = 600

    def providers():
        out = sorted(base_providers(), key=lambda p: rank(p, getattr(local, 'creative', True)))
        only = getattr(local, 'only', None)   # 'strong', 'rest' or None for all
        if only:
            out = [p for p in out if (rank(p)[0] == 0) == (only == 'strong')]
        return out

    def bench(*args, **kw):
        # a rate limit counts for every model of that key, not only for those this step may use
        only, local.only = getattr(local, 'only', None), None
        try:
            base_bench(*args, **kw)
        finally:
            local.only = only

    def complete(url, key, body):
        model, step = body['model'], getattr(local, 'step', '')
        cut = getattr(local, 'cut', set())
        sent = dict(body)
        if strong(model):
            sent['max_tokens'] = max(body['max_tokens'], ROOM)
        if 'integrate.api.nvidia.com' in url and 'nemotron-3.5-super' in model and (step in CHECKS or model in cut):
            sent['reasoning_effort'] = 'low'
        start = time.time()
        try:
            r, text = base_complete(url, key, sent)
        except requests.RequestException as ex:
            if not strong(model) or time.time() - start > 120:
                raise   # the usual rule: the model is set aside
            print('[auto] %s gave no reply, trying it once more | %s' % (model, str(ex)[:120]), flush=True)
            time.sleep(10)
            r, text = base_complete(url, key, sent)
        if r.status_code == 400 and sent != body:   # the bigger limit or the setting was refused
            r, text = base_complete(url, key, body)
        if r.status_code < 400 and getattr(r, 'stopped', '') == 'length':
            cut.add(model)
        return r, text

    def ask(prompt, check, size, avoid=None):
        step = next((name for start, name in steps if prompt.startswith(start)), 'other')
        local.step, local.cut, local.only = step, set(), None
        local.creative = step in CREATIVE
        patient = local.creative and time.time() - started < PATIENCE
        if step in STRONG_ONLY and not patient:
            raise SystemExit('no time left for the ' + step)
        if patient:
            local.only = 'strong'
        local.tries = 3 if patient else 2   # bad answers before a model is left
        try:
            try:
                return base_ask(prompt, check, size, avoid)
            except SystemExit:
                if not patient or step in STRONG_ONLY:
                    raise
                print('[auto] the strong models did not answer the %s, trying the others' % step, flush=True)
                local.only, local.tries = 'rest', 2
                return base_ask(prompt, check, size, avoid)
        finally:
            local.only = None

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
