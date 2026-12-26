#!/usr/bin/env python3
"""Step-by-step version of the OpenRouter code reel: script, critic, storyboard, design kit, scenes in small batches,
automatic checks, picture review, repair. Every video gets its own look, cast and kit. If it fails, the earlier pipelines
run, as before. Free OpenRouter limits are 20 requests a minute and 50 a day; one video needs about 12 to 16.

  python pipeline/code_reel_studio.py --out DIR
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import code_reel_openrouter as orm  # noqa: E402  (sets up the fallback chain)

ag, cr, base = orm.ag, orm.cr, orm.base
VISION = [m.strip() for m in (os.environ.get('OPENROUTER_VISION_MODELS')
          or 'google/gemma-4-31b-it:free,nvidia/nemotron-3.5-super-vl:free').split(',') if m.strip()]
MAX_CALLS = int(os.environ.get('OPENROUTER_MAX_CALLS') or 24)   # one bad run must not use the whole day's quota
CALLS = [0]
NO_THINK = set()     # models that refuse the reasoning setting
BATCH = 3
SHOTS = ('wide', 'close', 'split', 'cutaway', 'top', 'journey')
SOUNDS = ('whoosh', 'pop', 'click', 'ding', 'impact', 'rise', 'magic', 'shimmer', 'wind', 'water', 'fire', 'gear')


def ask(what, prompt, parse, size, think=True, models=None, images=()):
    """One request. Models are tried in order, twice; a rejected answer is explained to the next try."""
    key, note, errors = os.environ['OPENROUTER_API_KEY'], '', []
    for model in (models or orm.MODELS) * 2:
        if model in orm.GONE:
            continue
        if CALLS[0] >= MAX_CALLS:
            raise SystemExit('request budget used up (%d) at %s' % (MAX_CALLS, what))
        time.sleep(max(0.0, orm.LAST_CALL[0] + orm.GAP - time.time()))
        orm.LAST_CALL[0] = time.time()
        CALLS[0] += 1
        text = prompt + note
        content = [{'type': 'text', 'text': text}] + [{'type': 'image_url', 'image_url': {'url': u}} for u in images] if images else text
        body = {'model': model, 'temperature': 0.7, 'max_tokens': size, 'messages': [{'role': 'user', 'content': content}]}
        if think and model not in NO_THINK:
            body['reasoning'] = {'effort': 'high'}
        print('[studio] request %d: %s | %s' % (CALLS[0], what, model), flush=True)
        try:
            r, answer = base.stream(orm.URL, key, body)
            if r.status_code >= 400:
                errors.append('%s: HTTP %s %s' % (model, r.status_code, r.text[:200]))
                print('[studio]', errors[-1], flush=True)
                if r.status_code in (401, 402) or (r.status_code == 429 and ag.DAILY.search(r.text)):
                    break
                if r.status_code == 404:
                    orm.GONE.add(model)
                elif r.status_code == 429:
                    time.sleep(20)
                elif r.status_code == 400:
                    NO_THINK.add(model)
                    size = min(size, 32000)
                continue
            result = parse(answer.split('</think>')[-1])
            print('[studio] accepted: %s | %d characters' % (what, len(answer)), flush=True)
            return result
        except Exception as ex:  # noqa
            errors.append('%s: %s' % (model, str(ex)[:300]))
            print('[studio] rejected:', errors[-1], flush=True)
            note = '\n\nThe last answer was rejected: %s. Fix that and give the full answer again.' % str(ex)[:300]
    raise SystemExit('failed at %s: %s' % (what, ' | '.join(errors[-3:])))


def as_json(text):
    return json.loads(base.tidy(text))


def write_story(genre, used, recent):
    check = ag.check_story(False)
    shape = ('title, description (ending with hashtags), mood, format (short name of your approach), hook (short opening line, '
             'worded differently from line 1), %s, lines (9 to 12 narration lines of 6 to 14 words, Hindi words in Devanagari, '
             'English words in Latin letters), characters (object: id -> one English sentence on the look; empty if none)'
             % ag.VOICE_BRIEF)
    draft = ask('script', 'Write a Hindi short video script for Instagram Reels and YouTube Shorts. Area: %s.\nDo not repeat: %s.\n'
                'Approaches used recently, choose something different: %s.\n%s\n%s\nThink of several topics, keep the most '
                'watchable one, leave out unsure facts, and make every line something that can be SHOWN.\nReply with one JSON '
                'object only: %s.' % (genre, '; '.join(used) or 'none', '; '.join(recent) or 'none', ag.rules(), ag.examples(), shape),
                lambda t: check(as_json(t)), 24000)
    try:
        return ask('script critic', 'You are a strict editor of Hindi short videos. Judge this script: does line 1 stop the '
                   'scroll, is every fact true, does each line follow from the one before, is there a surprise and a clear '
                   'payoff, is any word filler or bookish? Then return the improved script.\n%s\n%s\nReply with one JSON object '
                   'only, with the same fields: %s.' % (json.dumps(draft, ensure_ascii=False), ag.rules(), shape),
                   lambda t: check(as_json(t)), 24000)
    except SystemExit as ex:
        print('[studio] critic skipped, keeping the draft |', str(ex)[:200], flush=True)
        return draft


def check_board(total, fixed):
    def parse(text):
        d = as_json(text)
        d['mode'] = fixed or str(d.get('mode') or '').lower().strip()
        if d['mode'] not in ('2d', '3d'):
            raise ValueError('mode must be 2d or 3d')
        for k in ('look', 'palette', 'cast', 'kit'):
            if not d.get(k):
                raise ValueError('missing ' + k)
        scenes = d.get('scenes')
        if not isinstance(scenes, list) or len(scenes) != total:
            raise ValueError('scenes must have exactly %d items' % total)
        shots = []
        for n, s in enumerate(scenes, 1):
            if not isinstance(s, dict) or not all(s.get(k) for k in ('idea', 'layout', 'camera')) \
                    or not isinstance(s.get('beats'), list) or len(s['beats']) < 3:
                raise ValueError('scene %d needs idea, shot, layout, camera and at least 3 beats' % n)
            shots.append(str(s.get('shot')).lower())
            if shots[-1] not in SHOTS:
                raise ValueError('scene %d shot must be one of %s' % (n, ', '.join(SHOTS)))
        if any(a == b for a, b in zip(shots, shots[1:])) or len(set(shots)) < 3:
            raise ValueError('use at least 3 shot types and never the same one twice in a row')
        return d
    return parse


def storyboard(story, numbered, total, fixed, guide):
    return ask(
        'storyboard',
        'You are the director of an animated vertical reel drawn with code. Plan it completely, write NO code.\n%s\nTopic: %s\n'
        'Characters: %s\nNarration, one scene per line:\n%s\n%s\nInvent a look, palette and cast that suit THIS topic. The same '
        'character and object looks the same in every scene. Each scene shows exactly what its line says so that it is clear with '
        'the sound off. When the line compares two things, show both side by side. Every ray, arrow or path visibly ends at its '
        'target. Vary place, scale and where the main subject stands; a character only appears when it helps.\nScreen is 1080 wide, '
        'use y 250..1380.\nReply with one JSON object only: {"mode": "2d or 3d", "look": "...", "palette": ["#..", 6 colors], '
        '"cast": "each character in detail", "kit": ["each shared object and background to build once"], "scenes": [exactly %d of '
        '{"idea": "what the viewer must understand", "shot": "one of %s", "layout": "positions and sizes", "camera": "...", '
        '"beats": [at least 3 of {"from": 0..1, "to": 0..1, "what": "..."}], "link": "how it continues from the previous scene", '
        '"sfx": [0 to 2 of {"at": 0..1, "sound": "one of %s"}]}]}'
        % (guide, story['title'], json.dumps(story['characters'], ensure_ascii=False), numbered,
           'Use mode "%s".' % fixed if fixed else 'Choose mode 2d or 3d.', total, '|'.join(SHOTS), '|'.join(SOUNDS)),
        check_board(total, fixed), 32000)


def make(out):
    name = os.environ.get('STYLE', '').strip()
    if name in ('', 'auto', 'cartoon-2d'):
        name, style, fixed = 'cartoon-2d', None, '2d'
    else:
        name, style = cr.pick_style()
        fixed = style.get('mode')
    start, CALLS[0] = time.time(), 0
    with open(os.path.join(base.KITDIR, 'polish.js'), encoding='utf-8') as fh:
        polish = fh.read()
    plain_build = cr.build

    def build(data):
        return plain_build(data).replace('\n</script></body>', '\n' + polish + '\n</script></body>', 1)

    genre = random.choice(ag.load(ag.CONFIG, {})['genres'])
    history = ag.load(ag.HISTORY, [])
    story = write_story(genre, [h.get('title', '') for h in history][-30:], [h['format'] for h in history if h.get('format')][-8:])
    lines, total = story['lines'], len(story['lines'])
    numbered = '\n'.join('%d. %s' % (i + 1, v) for i, v in enumerate(lines))
    if style is None:
        with open(os.path.join(base.KITDIR, 'example_2d.js'), encoding='utf-8') as fh:
            craft = base.CRAFT + '\nEXAMPLE of the craft (other topic; do not copy its objects, colors or layout):\n' \
                + fh.read().replace('T.wipe(p);', '')
    else:
        craft = cr.guide(style)
    board = storyboard(story, numbered, total, fixed, craft if style else base.CRAFT)
    mode, shots = board['mode'], board['scenes']
    api = cr.API_3D if mode == '3d' else cr.API_2D
    if mode == '2d' and name == 'cartoon-2d':
        api += base.TOON_API.replace('\nT.wipe(p,color) circle transition, call last', '')
    signature = 'function(THREE)' if mode == '3d' else 'function(x,H)'
    body = 'function(THREE,K)' if mode == '3d' else 'function(x,H,t,p,K)'
    design = json.dumps({k: board[k] for k in ('look', 'palette', 'cast', 'kit')}, ensure_ascii=False)
    cr.build = build
    browser = None
    try:
        browser = cr.Browser(mode, name)

        def parse_kit(text):
            code = orm.sections(text).get('KIT', '')
            return cr.check_code(browser)({'code': code})

        try:
            kit = ask('design kit', 'Write JavaScript for an animated reel.\n%s\nDesign: %s\nWrite only the body of %s that returns '
                      'an object of detailed drawing or builder functions for every character, object and background in the kit, '
                      'each made of many shapes with outline and shading and taking position and size, under 11000 characters in total. No while loops, no '
                      'Math.random, no comments.\nAnswer as plain text: the line === KIT === , the code, the line === END ===.'
                      % (api, design, signature), parse_kit, 40000)
        except SystemExit as ex:
            print('[studio] no shared kit |', str(ex)[:200], flush=True)
            kit = 'return {}'
        check = cr.check_code(browser, kit)

        def problems(code):
            found = browser.page.evaluate('([k,c]) => window.__audit(k,c)', [kit, code]) if mode == '2d' else []
            if code.count('\n') < 40:
                found.append('only %d lines: add the missing detail, depth and beats (60 to 90 lines)' % (code.count('\n') + 1))
            return found

        def write_scenes(what, todo, extra):
            """todo: scene numbers from 0. Returns {number: (code, remaining problems)}."""
            def parse(text):
                s, done = orm.sections(text), {}
                for i in todo:
                    try:
                        code = check({'code': s.get('SCENE %d' % (i + 1), '')})
                        done[i] = (code, problems(code))
                    except ValueError as ex:
                        print('[studio] scene %d failed the test |' % (i + 1), str(ex)[:200], flush=True)
                if not done:
                    raise ValueError('every scene failed to run')
                return done

            asked = '\n\n'.join('SCENE %d\nNarration: %s\nStoryboard: %s\n%s' % (i + 1, lines[i],
                                json.dumps(shots[i], ensure_ascii=False), extra.get(i, '')) for i in todo)
            return ask(what, 'Write JavaScript for some scenes of an animated reel.\n%s\nDesign: %s\nShared kit K (source, call '
                       'it, do not redefine it):\n%s\n%s\n\n%s\n\nFor each scene work out coordinates and beat timing first, then '
                       'write only the body of %s. 60 to 90 lines, every beat of the storyboard, text at least 40px, something '
                       'large moving until the end. No while loops, no Math.random, no comments, never "same as above".\nAnswer as '
                       'plain text: the line === SCENE n === before each scene, then === END ===. No code fences.'
                       % (api, design, kit[:14000], craft, asked, body), parse, 48000)

        good = {}
        for a in range(0, total, BATCH):
            todo = list(range(a, min(a + BATCH, total)))
            try:
                good.update(write_scenes('scenes %d-%d' % (a + 1, todo[-1] + 1), todo, {}))
            except SystemExit as ex:
                print('[studio] batch failed |', str(ex)[:200], flush=True)

        wrong = {i: list(v[1]) for i, v in good.items() if v[1]}
        reviewed = set()
        if mode == '2d':
            ids = sorted(good)
            for a in range(0, len(ids), 4):
                group = ids[a:a + 4]
                if time.time() - start > 70 * 60:
                    break
                try:
                    sheets = [browser.page.evaluate('([k,c]) => window.__sheet(k,c)', [kit, good[i][0]]) for i in group]

                    def parse_review(text):
                        found = {int(v['scene']) - 1: (float(v['score']), [str(f) for f in v.get('fixes') or []][:4])
                                 for v in as_json(text)['scenes']}
                        if not set(found) & set(group):
                            raise ValueError('use the given scene numbers')
                        return found

                    verdicts = ask('picture review', 'Each picture shows the start, middle and end of one animated scene. Judge '
                                   'as a strict animation director: clear without sound, objects recognisable, overlaps, things '
                                   'off screen, empty space, rays or arrows missing their target, real change over time.\n%s\n'
                                   'Reply with JSON only: {"scenes": [{"scene": number, "score": 1-10, "fixes": [concrete '
                                   'drawing changes]}]}' % '\n'.join('Picture %d is scene %d. Narration: %s. Intended: %s'
                                   % (n + 1, i + 1, lines[i], shots[i]['idea']) for n, i in enumerate(group)),
                                   parse_review, 6000, False, VISION, sheets)
                    for i, (score, fixes) in verdicts.items():
                        if i in group:
                            reviewed.add(i)
                            print('[studio] scene %d score %s' % (i + 1, score), flush=True)
                            if score < 8:
                                wrong.setdefault(i, []).extend(fixes)
                except Exception as ex:  # noqa
                    print('[studio] review failed |', str(ex)[:200], flush=True)
                except SystemExit as ex:
                    print('[studio] review failed |', str(ex)[:200], flush=True)
            if len(reviewed) < len(good):
                print('::warning::picture review skipped for %d of %d scenes' % (len(good) - len(reviewed), len(good)), flush=True)

        fix = sorted(set(wrong) | (set(range(total)) - set(good)))
        for a in range(0, len(fix), BATCH):
            todo = fix[a:a + BATCH]
            extra = {i: 'Fix: %s\nCurrent code:\n%s' % ('; '.join(wrong[i]), good[i][0][:6000]) for i in todo if i in good}
            try:
                for i, v in write_scenes('repair %d scenes' % len(todo), todo, extra).items():
                    if i not in good or len(v[1]) <= len(good[i][1]):
                        good[i] = v
            except SystemExit as ex:
                print('[studio] repair skipped |', str(ex)[:200], flush=True)
    finally:
        cr.build = plain_build
        if browser:
            browser.browser.close()
            browser.pw.stop()

    if not good or (total - len(good)) * 4 > total:
        raise SystemExit('Too many scenes failed (%d of %d)' % (total - len(good), total))
    scenes, last = [], good[min(good)][0]
    for i in range(total):
        last = good[i][0] if i in good else last
        scenes.append(last)
    cues = []
    for i, s in enumerate(shots):
        if i:
            cues.append({'line': i, 'offset': 0, 'sound': 'whoosh', 'volume': 0.2, 'dur': 0.8})
        for c in (s.get('sfx') or [])[:2]:
            try:
                if c['sound'] in SOUNDS:
                    offset = max(0.2, min(1.0, float(c['at'])) * len(lines[i].split()) * 0.38)   # rough spoken length
                    cues.append({'line': i, 'offset': round(offset, 2), 'sound': c['sound'], 'volume': 0.3, 'dur': 1.8})
            except (KeyError, TypeError, ValueError):
                pass
    os.makedirs(out, exist_ok=True)
    files = {'index.html': build({'mode': mode, 'style': name, 'hook': story['hook'], 'lines': lines, 'kit': kit, 'scenes': scenes}),
             'video.json': json.dumps({'width': 1080, 'height': 1920, 'fps': 30, 'duration': 60, 'tts': {'language': 'hi-IN'}}),
             'post.json': json.dumps({'title': story['title'], 'description': story['description']}, ensure_ascii=False),
             'package.json': json.dumps({'name': 'video', 'private': True,
                                         'dependencies': {'three': '0.160.0'} if mode == '3d' else {}}),
             'audio.json': json.dumps({'auto': {'sfx': False}, 'sfx': cues}),
             'story.json': json.dumps({'title': story['title'], 'format': str(story.get('format') or '').split(':')[0]},
                                      ensure_ascii=False)}
    for filename, content in files.items():
        with open(os.path.join(out, filename), 'w', encoding='utf-8') as fh:
            fh.write(content)
    print('[studio] ready: %s | %s | %s | %d requests | %d min' % (name, mode, story['title'], CALLS[0], (time.time() - start) / 60),
          flush=True)


orm.make = make

if __name__ == '__main__':
    orm.probe.main()
