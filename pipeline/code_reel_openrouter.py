#!/usr/bin/env python3
"""Entry point of the code reels workflow. With OPENROUTER_API_KEY set, the reel is made with a few LARGE requests to
Nemotron 3 Ultra, then GLM 5.3 (both free): 1) script, 2) look, shared code and every scene, 3) only if needed, one
repair request for the scenes that failed the browser test or the picture review. If that does not work, the usual
small-request pipeline (code_reel_split.py / code_reel.py) runs on the other providers.

Free OpenRouter limits: 20 requests a minute, 50 a day (1000 a day once 10 credits were ever bought).

  python pipeline/code_reel_openrouter.py --out DIR
"""
import json
import os
import random
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_generate as ag  # noqa: E402
import code_reel as cr  # noqa: E402
import code_reel_probe as probe  # noqa: E402  (also loads code_reel_split and code_reel_run)
import code_reel_run as base  # noqa: E402

URL = 'https://openrouter.ai/api/v1/chat/completions'
DEFAULT = 'nvidia/nemotron-3-ultra-550b-a55b:free,z-ai/glm-5.3:free'
MODELS = [m.strip() for m in (os.environ.get('OPENROUTER_MODELS') or DEFAULT).split(',') if m.strip()]
GAP = 3.5            # seconds between OpenRouter calls
LAST_CALL = [0.0]
GONE = set()         # models that do not exist any more
MARK = re.compile(r'^[ \t]*={3,}[ \t]*(META|KIT|SCENE[ \t]+\d+|END)[ \t]*={3,}[ \t]*$', re.M | re.I)
plain_providers = ag.providers


def ask_or(what, prompt, parse, size):
    """One large request. Each model gets up to two tries; a rejected answer is explained to the next try."""
    key = os.environ['OPENROUTER_API_KEY']
    note, errors = '', []
    for model in MODELS * 2:
        if model in GONE:
            continue
        if base.UNTIL[0] and time.time() > base.UNTIL[0]:
            errors.append('out of time')
            break
        time.sleep(max(0.0, LAST_CALL[0] + GAP - time.time()))
        LAST_CALL[0] = time.time()
        print('[openrouter] request: %s | %s' % (what, model), flush=True)
        try:
            r, text = base.stream(URL, key, {'model': model, 'temperature': 0.7, 'max_tokens': size,
                                             'messages': [{'role': 'user', 'content': prompt + note}]})
            if r.status_code >= 400:
                errors.append('%s: HTTP %s %s' % (model, r.status_code, r.text[:200]))
                print('[openrouter]', errors[-1], flush=True)
                if r.status_code in (401, 402) or (r.status_code == 429 and ag.DAILY.search(r.text)):
                    break   # bad key, or the daily quota is used up
                if r.status_code == 429:
                    try:
                        wait = float(r.headers.get('retry-after') or 30)
                    except ValueError:
                        wait = 30.0
                    time.sleep(min(wait, 90) + 1)
                elif r.status_code == 404:
                    GONE.add(model)
                elif r.status_code == 400:
                    size = min(size, 32000)   # this host allows a shorter answer
                continue
            result = parse(text.split('</think>')[-1])
            print('[openrouter] accepted: %s | %s | %d characters' % (what, model, len(text)), flush=True)
            return result
        except Exception as ex:  # noqa
            errors.append('%s: %s' % (model, str(ex)[:300]))
            print('[openrouter] rejected:', errors[-1], flush=True)
            note = '\n\nThe last answer was rejected: %s. Fix that and give the full answer again.' % str(ex)[:300]
    raise SystemExit('OpenRouter failed at %s: %s' % (what, ' | '.join(errors[-4:])))


def sections(text):
    parts = MARK.split(text)
    return {' '.join(n.upper().split()): body.strip() for n, body in zip(parts[1::2], parts[2::2])}


def write_story(genre, used, recent):
    check = ag.check_story(False)
    return ask_or(
        'script',
        'Write a Hindi short video script for Instagram Reels and YouTube Shorts. Area: %s.\nDo not repeat or closely resemble: '
        '%s.\nApproaches used recently, choose something different: %s.\n%s\n%s\n'
        'Work in this order before answering: think of several specific topics and keep the most watchable one; check its facts '
        'and leave out anything unsure; write the script as a chain of cause and effect where every line can be SHOWN; then '
        'review your own draft as a strict editor and rewrite every weak or bookish line.\n'
        'Reply with one JSON object only: title, description (ending with hashtags), mood, format (short name of your approach), '
        'hook (short opening line), %s, lines (9 to 12 narration lines of 6 to 14 words, Hindi words in Devanagari, English words '
        'in Latin letters), characters (object: id -> one English sentence on the look; empty object if none).'
        % (genre, '; '.join(used) or 'none yet', '; '.join(recent) or 'none yet', ag.rules(), ag.examples(), ag.VOICE_BRIEF),
        lambda text: check(json.loads(base.tidy(text))), 20000)


def make(out):
    name = os.environ.get('STYLE', '').strip()
    if name in ('', 'auto', 'cartoon-2d'):
        name, style, fixed = 'cartoon-2d', None, '2d'
    else:
        name, style = cr.pick_style()
        fixed = style.get('mode')
    genre = random.choice(ag.load(ag.CONFIG, {})['genres'])
    history = ag.load(ag.HISTORY, [])
    story = write_story(genre, [h.get('title', '') for h in history][-30:], [h['format'] for h in history if h.get('format')][-8:])
    lines = story['lines']
    total = len(lines)
    numbered = '\n'.join('%d. %s' % (i + 1, v) for i, v in enumerate(lines))

    apis = []
    if fixed != '3d':
        toon = base.TOON_API if name == 'cartoon-2d' else ''
        apis.append('MODE 2d. KIT is the body of function(x,H) returning an object of drawing functions; each SCENE is the body of '
                    'function(x,H,t,p,K) drawing one frame.\n' + cr.API_2D + toon)
    if fixed != '2d':
        apis.append('MODE 3d. KIT is the body of function(THREE) returning an object of builder functions; each SCENE is the body of '
                    'function(THREE,K).\n' + cr.API_3D)
    if style is None:
        with open(os.path.join(base.KITDIR, 'example_2d.js'), encoding='utf-8') as fh:
            craft = base.CRAFT + '\nEXAMPLE of the wanted craft (different topic, do not copy its objects):\n' + fh.read()
    else:
        craft = cr.guide(style)

    browsers = {}

    def browser_for(mode):
        if mode not in browsers:
            for old in list(browsers):
                b = browsers.pop(old)
                b.browser.close()
                b.pw.stop()
            browsers[mode] = cr.Browser(mode, name)
        return browsers[mode]

    def parse_film(text):
        s = sections(text)
        meta = json.loads(base.tidy(s.get('META', '')))
        mode = fixed or str(meta.get('mode') or '').lower().strip()
        if mode not in ('2d', '3d'):
            raise ValueError('META mode must be 2d or 3d')
        browser = browser_for(mode)
        kit = cr.check_code(browser)({'code': s['KIT']}) if s.get('KIT') else 'return {}'
        check = cr.check_code(browser, kit)
        good, bad = {}, {}
        for i in range(total):
            code = s.get('SCENE %d' % (i + 1), '')
            try:
                good[i] = check({'code': code})
            except ValueError as ex:
                bad[i] = (cr.clean(code), str(ex)[:300])
        if len(good) * 2 < total:
            raise ValueError('most scenes failed the test: ' + '; '.join('scene %d: %s' % (i + 1, e) for i, (_, e) in bad.items())[:600])
        return mode, meta, kit, good, bad

    try:
        mode, meta, kit, good, bad = ask_or(
            'all scenes',
            'You make a complete animated reel by writing JavaScript.\n%s\n%s\nTopic: %s\nCharacters: %s\nNarration, one scene '
            'per line:\n%s\n\nPlan the whole film first: one visual thread, a palette, the recurring characters and objects, and '
            'for every scene the layout with coordinates and at least 3 timed beats. Neighbouring scenes must look clearly '
            'different. Then write ALL the code in this one answer. Never shorten, skip or write "same as above": every scene is '
            'complete, about 60 to 90 lines. No while loops, no Math.random, no comments.\n\n'
            'Answer in exactly this layout, plain text, no code fences. Each marker is on its own line:\n'
            '=== META ===\n{"mode": "2d or 3d", "look": "...", "scenes": [one English sentence per scene]}\n'
            '=== KIT ===\n(code of the shared helpers)\n=== SCENE 1 ===\n(code)\n=== SCENE 2 ===\n(code)\n'
            '... one block for each of the %d scenes ...\n=== END ==='
            % ('\n\n'.join(apis), craft, story['title'], json.dumps(story['characters'], ensure_ascii=False), numbered, total),
            parse_film, 60000)
        browser = browser_for(mode)
        notes = meta.get('scenes') if isinstance(meta.get('scenes'), list) else []
        todo = {i: (code, 'it failed the test: ' + err) for i, (code, err) in bad.items()}
        scores = {}
        if mode == '2d':
            for i, code in good.items():
                try:
                    sheet = browser.page.evaluate('([k,c]) => window.__sheet(k,c)', [kit, code])
                    verdict = base.review_picture(ag, sheet, lines[i], notes[i] if i < len(notes) else '')
                    if verdict:
                        scores[i] = verdict[0]
                        print('[openrouter] scene %d score %s' % (i + 1, verdict[0]), flush=True)
                        if verdict[0] < 7 and verdict[1]:
                            todo[i] = (code, 'a director saw the frames: ' + '; '.join(verdict[1]))
                except Exception as ex:  # noqa
                    print('[openrouter] scene %d not reviewed |' % (i + 1), str(ex)[:200], flush=True)

        if todo:
            check = cr.check_code(browser, kit)

            def parse_fixes(text):
                s = sections(text)
                fixed_scenes = {}
                for i in todo:
                    try:
                        fixed_scenes[i] = check({'code': s.get('SCENE %d' % (i + 1), '')})
                    except ValueError as ex:
                        print('[openrouter] scene %d fix failed |' % (i + 1), str(ex)[:200], flush=True)
                if not fixed_scenes:
                    raise ValueError('no repaired scene passed the test')
                return fixed_scenes

            blocks = '\n\n'.join('SCENE %d\nNarration: %s\nProblem: %s\nCurrent code:\n%s' % (i + 1, lines[i], why, code[:6000])
                                 for i, (code, why) in sorted(todo.items()))
            try:
                good.update(ask_or(
                    'repair %d scenes' % len(todo),
                    'Repair these scenes of an animated reel.\n%s\nShared kit K (source):\n%s\n\n%s\n\nReturn every listed '
                    'scene complete, as plain text with the marker === SCENE n === on its own line before each, then === END ===. '
                    'No code fences, no while loops, no Math.random, no comments.'
                    % (apis[-1 if mode == '3d' else 0], kit, blocks), parse_fixes, 60000))
            except SystemExit as ex:
                print('[openrouter] repair skipped |', str(ex)[:300], flush=True)
    finally:
        for b in browsers.values():
            b.browser.close()
            b.pw.stop()

    if (total - len(good)) * 4 > total:
        raise SystemExit('Too many scenes failed (%d of %d)' % (total - len(good), total))
    scenes, last = [], good[min(good)]
    for i in range(total):
        last = good.get(i, last)
        scenes.append(last)
    os.makedirs(out, exist_ok=True)
    files = {'index.html': cr.build({'mode': mode, 'style': name, 'hook': story['hook'], 'lines': lines, 'kit': kit, 'scenes': scenes}),
             'video.json': json.dumps({'width': 1080, 'height': 1920, 'fps': 30, 'duration': 60, 'tts': {'language': 'hi-IN'}}),
             'post.json': json.dumps({'title': story['title'], 'description': story['description']}, ensure_ascii=False),
             'package.json': json.dumps({'name': 'video', 'private': True,
                                         'dependencies': {'three': '0.160.0'} if mode == '3d' else {}}),
             'story.json': json.dumps({'title': story['title'], 'format': str(story.get('format') or '').split(':')[0]},
                                      ensure_ascii=False)}
    for filename, content in files.items():
        with open(os.path.join(out, filename), 'w', encoding='utf-8') as fh:
            fh.write(content)
    print('[openrouter] ready:', name, '|', mode, '|', genre, '|', story['title'], flush=True)


def without_openrouter():
    """For the model check: it must not spend the small daily OpenRouter quota."""
    out = plain_providers()
    return [p for p in out if p[0] != 'openrouter'] or out


def big_requests_first(chunked):
    def go(*args):
        if os.environ.get('OPENROUTER_API_KEY'):
            try:
                return make(args[-1])
            except (SystemExit, Exception) as ex:  # noqa
                print('[openrouter] falling back to the other providers |', str(ex)[:400], flush=True)
        else:
            print('[openrouter] OPENROUTER_API_KEY is not set, using the other providers', flush=True)
        others = ag.providers
        ag.providers = lambda: [p for p in others() if p[0] != 'openrouter'] or others()
        return chunked(*args)
    return go


base.direct_2d = big_requests_first(base.direct_2d)
cr.generate = big_requests_first(cr.generate)
ag.providers = without_openrouter

if __name__ == '__main__':
    probe.main()
