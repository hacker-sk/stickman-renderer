#!/usr/bin/env python3
"""Code reels with shared work and small chunks, on top of code_reel_run.py. Groq writes the script, visual bible and
storyboard (4 lines at a time); Nemotron 120B writes the drawing code (helpers in 2 parts, each scene as set + action).
Each role falls back to the other providers.

  python pipeline/code_reel_split.py --out DIR
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import code_reel_run as base  # noqa: E402

BATCH = 4                # storyboard lines per request
TWO_PARTS = 55 * 60      # after this many seconds a scene is written in one request
RUN = '([k,c]) => { try { window.__sheet(k,c); return {e:""} } catch (e) { return {e:String(e)} } }'
PLAIN_SET = "H.sky('#0b3954','#087e8b');H.T.hills(1210,'#06283d',60,t*8);H.T.particles('dust',30);"


def check_part(cr, browser, kit, before=None):
    """before=None: the set (only has to run). Otherwise the action, tested together with the set (detail and motion)."""
    full = None if before is None else cr.check_code(browser, kit)

    def check(d):
        code = cr.clean(d.get('code'))
        if full:
            full({'code': join(before, code)})
            return code
        bad = cr.BANNED.search(cr.TOKEN.sub(' ', code))
        if len(code) < 100 or len(code) > 6000 or bad:
            raise ValueError('code must be 100 to 6000 characters and must not use while, window, document or timers')
        err = browser.page.wait_for_function(RUN, arg=[kit, code], timeout=30000).json_value()['e']
        if err:
            raise ValueError(err)
        return code
    return check


def join(a, b):
    return '{\n%s\n}\n{\n%s\n}' % (a, b)


def direct(ag, cr, out):
    start = time.time()
    everyone = ag.providers
    role = ['plan']

    def by_role():
        """plan: Groq, Nemotron 120B, the rest. code: Nemotron 120B, other NVIDIA, Groq, OpenRouter."""
        def rank(p):
            nvidia = p[0].startswith('nvidia')
            nemotron = nvidia and 'nemotron-3.5-super' in p[3]
            if role[0] == 'code':
                return 0 if nemotron else 1 if nvidia else 2 if p[0].startswith('groq') else 3
            return 0 if p[0].startswith('groq') else 1 if nemotron else 2 if nvidia else 3
        return sorted(everyone(), key=rank)

    ag.providers = by_role

    genre = random.choice(ag.load(ag.CONFIG, {})['genres'])
    history = ag.load(ag.HISTORY, [])
    used = [h.get('title', '') for h in history][-30:]
    brief = ag.make_brief(genre, used, [h['format'] for h in history if h.get('format')][-8:])
    story = ag.ask(
        'Write a Hindi short video script for Reels. Area: %s.\nDo not repeat: %s.\n%s\n%s\nTOPIC BRIEF: %s\n'
        'Build a chain of cause and effect: a puzzle, how it really works step by step, a twist, a payoff. Every line must be '
        'something that can be SHOWN. Return JSON with: title, description (ending with hashtags), mood, format, hook, %s, '
        'lines (9 to 12 lines of 6 to 14 words, Hindi in Devanagari, English words in Latin letters), characters (object).'
        % (genre, '; '.join(used) or 'none yet', ag.rules(), ag.examples(),
           json.dumps(brief, ensure_ascii=False), ag.VOICE_BRIEF), ag.check_story(False), 6000)
    story = ag.review(story, False)
    lines = story['lines']
    numbered = '\n'.join('%d. %s' % (i + 1, v) for i, v in enumerate(lines))
    bible = ag.ask(
        '%s\nTopic: %s\nNarration:\n%s\nWrite the visual bible: one visual thread that evolves through the film, the recurring '
        'characters and objects (exact shapes and colors), palette of 6 hex colors. Return JSON {"bible": {...}}.'
        % (base.CRAFT, story['title'], numbered), base.text_field('bible', 200), 4000)
    bible = json.dumps(bible, ensure_ascii=False)[:1200]

    board = []
    for first in range(0, len(lines), BATCH):
        part = lines[first:first + BATCH]
        board += ag.ask(
            '%s\nBible: %s\nWhole narration (for context):\n%s\nPrevious shot: %s\nStoryboard ONLY lines %d to %d. Screen is '
            '1080 wide, use y 240..1390. For each give: idea (what the viewer must understand), set (background and fixed '
            'things with positions), shot (main objects with positions and sizes), camera, beats (at least 3 of '
            '{"from":0..1,"to":0..1,"what":...}), link (how it follows the previous shot).\n'
            'Return JSON {"shots": [...]} with exactly %d items.'
            % (base.CRAFT, bible, numbered, json.dumps(board[-1] if board else 'none', ensure_ascii=False)[:600],
               first + 1, first + len(part), len(part)), base.check_board(len(part)), 5000)

    role[0] = 'code'
    api = cr.API_2D + base.TOON_API
    browser = cr.Browser('2d', 'cartoon-2d')
    halves = []
    for what in ('the recurring characters and creatures', 'the recurring objects, machines and places'):
        try:
            halves.append(ag.ask(
                'You write JavaScript for an animated reel.\n%s\nBible: %s\nWrite only the body of function(x,H) that returns an '
                'object of up to 3 drawing functions (x,y,scale,...) for %s, each made of many shapes with outline and shading. '
                'Return JSON {"code": "..."}. No while loops, no Math.random, no comments.' % (api, bible, what),
                cr.check_code(browser), 6000))
        except SystemExit as ex:
            print('[code_reel] a helper part failed |', str(ex)[:200], flush=True)
    kit = 'return Object.assign({},%s);' % ','.join('(()=>{\n%s\n})()' % h for h in halves) if halves else 'return {}'
    helpers = browser.page.evaluate(
        "c => Object.entries(new Function('x','H',c)(document.getElementById('c').getContext('2d'),{}) || {})"
        ".map(([n,f]) => 'K.' + n + String(f).split(/=>|\\{/)[0].replace(/^[^(]*/, '')).join('; ')", kit)

    with open(os.path.join(base.KITDIR, 'example_2d.js'), encoding='utf-8') as fh:
        example = fh.read()
    scenes, failed = [], 0
    for i, line in enumerate(lines):
        head = ('You write JavaScript for scene %d of %d.\n%s\nBible: %s\nShared helpers: %s\nNarration: %s\nStoryboard: %s\n'
                % (i + 1, len(lines), api, bible, helpers[:700], line, json.dumps(board[i], ensure_ascii=False)[:1200]))
        tail = ('\nReturn JSON {"code": "..."}: only statements for the body of function(x,H,t,p,K). '
                'No while loops, no Math.random, no comments.')
        before = ''
        if time.time() - start < TWO_PARTS:
            try:
                before = ag.ask(head + 'PART 1 of 2, the SET only: background, ground, buildings, depth layers, ambient motion and '
                                'T.cam. No characters or main objects. About 30 compact lines.' + tail,
                                check_part(cr, browser, kit), 5000)
            except (SystemExit, Exception) as ex:  # noqa
                print('[code_reel] scene %d plain set |' % (i + 1), str(ex)[:200], flush=True)
                before = PLAIN_SET
        task = (head + ('The set is already drawn by this code, do not draw it again or call T.cam:\n%s\nPART 2 of 2, the ACTION: '
                        % before[:2500] if before else 'Draw the background and then the ACTION. ')
                + 'main objects, characters and every beat timed with T.seg(p,from,to). About 50 compact lines.\n'
                'EXAMPLE of the wanted craft (different topic, do not copy its objects):\n' + example + tail)
        try:
            action = ag.ask(task, check_part(cr, browser, kit, before), 6000)
        except SystemExit as ex:
            print('[code_reel] scene %d failed |' % (i + 1), str(ex)[:200], flush=True)
            failed += 1
            scenes.append(None)
            continue
        if time.time() - start < base.BUDGET:
            try:
                def look(code):
                    sheet = browser.page.evaluate('([k,c]) => window.__sheet(k,c)', [kit, join(before, code)])
                    return base.review_picture(ag, sheet, line, board[i])

                verdict = look(action)
                if verdict:
                    print('[code_reel] scene %d score %s | %s' % (i + 1, verdict[0], '; '.join(verdict[1])[:300]), flush=True)
                if verdict and verdict[0] < 8 and verdict[1]:
                    better = ag.ask(task + '\n\nYOUR CURRENT PART 2:\n' + action + '\n\nA director saw the rendered frames. '
                                    'Apply these fixes, keep what works:\n- ' + '\n- '.join(verdict[1]),
                                    check_part(cr, browser, kit, before), 6000)
                    again = look(better)
                    if not again or again[0] >= verdict[0]:
                        action = better
            except (SystemExit, Exception) as ex:  # noqa
                print('[code_reel] scene %d kept without review |' % (i + 1), str(ex)[:200], flush=True)
        scenes.append(join(before, action))
    if failed * 4 > len(scenes):
        raise SystemExit('Too many scenes failed (%d of %d)' % (failed, len(scenes)))
    good = next(s for s in scenes if s)
    for i, s in enumerate(scenes):
        good = s or good
        scenes[i] = good

    os.makedirs(out, exist_ok=True)
    data = {'mode': '2d', 'style': 'cartoon-2d', 'hook': story['hook'], 'lines': lines, 'kit': kit, 'scenes': scenes}
    files = {'index.html': cr.build(data),
             'video.json': json.dumps({'width': 1080, 'height': 1920, 'fps': 30, 'duration': 60, 'tts': {'language': 'hi-IN'}}),
             'post.json': json.dumps({'title': story['title'], 'description': story['description']}, ensure_ascii=False),
             'package.json': json.dumps({'name': 'video', 'private': True, 'dependencies': {}}),
             'story.json': json.dumps({'title': story['title'], 'format': str(story.get('format') or '').split(':')[0]},
                                      ensure_ascii=False)}
    for name, text in files.items():
        with open(os.path.join(out, name), 'w', encoding='utf-8') as fh:
            fh.write(text)
    print('[code_reel] ready: cartoon-2d |', genre, '|', story['title'])


base.direct_2d = direct

if __name__ == '__main__':
    base.main()
