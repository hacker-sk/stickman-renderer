#!/usr/bin/env python3
"""Entry point of the code reels workflow: code_reel.py plus the quality contract, tolerant reading of model answers and
a director pipeline for 2D (storyboard, code, visual review). Order: Kimi K3.1 Pro, DeepSeek V4.1 Flash (both NVIDIA), Groq, Nemotron 120B, other NVIDIA,
OpenRouter. The other workflows are not touched.

  python pipeline/code_reel_run.py --out DIR
"""
import json
import os
import random
import re
import sys
import time

import requests

FENCE = re.compile(r'```[a-zA-Z]*[ \t]*\n(.*?)```', re.S)

API_3D = '''Three.js 0.160 is given as THREE (no imports, loaders, texture files or TextGeometry).
The page already has the camera (it frames your subject and orbits), lights, shadows, background and dust: never make your own.
Return {subject, background:[topColor,bottomColor], update(t,p)}. subject is ONE THREE.Group holding the focal object, compact and
about equally wide and tall (roughly 6 units). No ground, floor, island, wall or far away objects.
Helpers: G.mat(color,{metal,rough,glow}) material; G.gear(radius,teeth,depth,color) a detailed toothed wheel facing +z, turn it with
gear.rotation.z (meshing gears turn opposite ways, speed inverse to teeth).
Build rich detail from 20 or more meshes (bevels, rings, rods, rivets, pointers, layers). At least 5 parts move on their own in
update(t,p): spinning, orbiting, assembling from apart, opening, pulsing. Set positions from t and p only (no accumulating).
Use RND() for random numbers.'''

QUALITY_2D = '''
Also available: H.gear(x,y,radius,teeth,angle,color) and H.glow(x,y,radius,color).
Draw rich layered pictures: detailed background, middle and large foreground focal object, shading and highlights. At least 5
things move with t and p (parts assemble, turn, travel, grow), with easing, never only one small object.'''

BRAINSTORM = '''\nFor every line, first think of three different visual ideas and keep the clearest and most surprising one. Each
scene description names one large focal object that shows exactly what the line says, at least 4 moving parts and what they do
over time. Neighbouring scenes must look clearly different (object, action, colors). One or two sentences per scene.'''


def tidy(text):
    """The model's answer as one clean JSON object, or a ValueError that is sent back to the model."""
    text = text.split('</think>')[-1].strip()
    if not text:
        raise ValueError('the answer was empty; think briefly and reply with the JSON object')
    reader = json.JSONDecoder(strict=False)   # allows real line breaks inside code strings
    best, size = None, 0
    pos = text.find('{')
    while pos >= 0:
        try:
            data, end = reader.raw_decode(text, pos)
            if isinstance(data, dict) and end - pos > size:
                best, size = data, end - pos
            pos = text.find('{', end)
        except ValueError:
            pos = text.find('{', pos + 1)
    if best is None or ('code' not in best and FENCE.search(text) and len(best) == 0):
        block = FENCE.search(text)            # code sent as a code block instead of JSON
        if not block:
            raise ValueError('no readable JSON object in the answer; reply with one JSON object only')
        best = {'code': block.group(1)}
    return json.dumps(best, ensure_ascii=False)


HERE = os.path.dirname(os.path.abspath(__file__))
KITDIR = os.path.join(os.path.dirname(HERE), 'jobs', 'code_reel')
# NVIDIA order; matched by substring against auto_generate.NVIDIA_MODELS
NVIDIA_ORDER = ('nemotron-3.5-super', 'ultra', 'kimi', 'minimax', 'glm')
VISION = 'nvidia/nemotron-3.5-super-vl-120b-a12b'
# tried before Groq, on every NVIDIA key; check_models.py shows in the run log whether the key can use them
FIRST = ('moonshotai/kimi-k3.1-pro', 'deepseek-ai/deepseek-v4.1-flash')
REVIEWERS = (FIRST[1], VISION)   # picture review: DeepSeek, then Nemotron
BUDGET = 75 * 60   # after this many seconds the visual review is skipped, so the job ends inside its timeout
SILENCE = 300   # seconds without any new text or thinking before a model counts as not answering; no total limit
UNTIL = [None]  # code_reel_studio.py: a clock time after which a running OpenRouter answer is cut off


def stream(url, key, body):
    """Streamed chat call with no total time limit: it goes on as long as the model keeps sending. Errors return at once."""
    r = requests.post(url, headers={'Authorization': 'Bearer ' + key}, json=dict(body, stream=True), timeout=SILENCE, stream=True)
    if r.status_code >= 400:
        return r, ''
    last = time.time()
    parts = []
    for line in r.iter_lines():
        if line.startswith(b'data:'):
            data = line[5:].strip()
            if data == b'[DONE]':
                break
            event = json.loads(data)
            if event.get('error'):              # the provider failed in the middle: keep what already arrived
                if ''.join(parts).strip():
                    break
                raise requests.ConnectionError('provider error: %s' % str(event['error'])[:200])
            for c in event.get('choices') or []:
                delta = c.get('delta') or {}
                if delta.get('content') or delta.get('reasoning_content') or delta.get('reasoning'):
                    last = time.time()
                parts.append(delta.get('content') or '')
        if UNTIL[0] and time.time() > UNTIL[0]:
            if ''.join(parts).strip():
                break
            raise requests.Timeout('out of time')
        if time.time() - last > SILENCE:   # only keep-alive or empty lines for too long
            raise requests.Timeout('no output for %d seconds' % SILENCE)
    return r, ''.join(parts)


TOON_API = """
const T=H.T gives the animation toolkit. USE IT instead of building everything from rectangles:
T.seg(p,a,b) 0..1 progress of one beat between p=a and p=b; T.ease(k) smooth; T.back(k) overshoot pop
T.at(x,y,scale,rot,()=>{...}) draw a group moved/scaled/rotated; T.cam(zoom,focusX,focusY,shake) camera, call right after the background
T.guy(x,feetY,scale,{pose,pose2,k,face,color,flip}) jointed character; pose: stand walk run point think cheer shock sit carry
  (pose turns into pose2 as k goes 0..1); face: happy sad wow angry
T.draw([[x,y],...],k,color,width) line that draws itself; T.arrow(x1,y1,x2,y2,k,color,width); T.burst(x,y,k,color,count,radius)
T.particles('bubbles'|'sparks'|'rain'|'dust',count,color); T.waves(y,color,amp); T.hills(y,color,amp,shift)
T.mesh(x,y,radius1,radius2,direction,angle,color1,color2) two meshing gears; T.label(text,x,y,k,color,background) popping tag
T.wipe(p,color) circle transition, call last"""

CRAFT = """You are an animation director making a 2D explainer film. Every scene is a small story, never a static object:
beat 1 sets up the place, beat 2 is a visible cause, beat 3 is its effect or surprise. Show mechanisms working (cutaway, before
and after, journey of one object, comparison of size or time), with a character reacting where it helps. Depth: background,
middle, large foreground focus. The camera moves with purpose. Draw real recognisable things from many parts, never a plain
circle or box standing in for an object."""


def text_field(name, low):
    def check(d):
        if not d.get(name) or len(json.dumps(d.get(name), ensure_ascii=False)) < low:
            raise ValueError('%s is missing or far too short; be specific and detailed' % name)
        return d[name]
    return check


def check_board(count):
    def check(d):
        shots = d.get('shots')
        if not isinstance(shots, list) or len(shots) != count:
            raise ValueError('shots must have exactly %d items' % count)
        for s in shots:
            if not isinstance(s, dict) or not isinstance(s.get('beats'), list) or len(s['beats']) < 3:
                raise ValueError('every shot needs idea, shot, camera and at least 3 beats')
        return shots
    return check


def review_picture(ag, sheet, line, shot):
    """A vision model looks at 3 rendered moments and says what is wrong. None if no answer."""
    prompt = ('Three moments (start, middle, end) of one animated scene, left to right. Narration: %s\nIntended: %s\n'
              'Judge as a strict animation director. Captions are added later, ignore their absence. Check: can a viewer '
              'understand the idea without sound, are objects recognisable, overlaps or things off screen, empty space, clear change '
              'between moments. Return JSON {"score": 1-10, "fixes": [up to 5 concrete drawing changes]}.'
              % (line, json.dumps(shot, ensure_ascii=False)))
    keys = [os.environ.get(n) for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3')]
    for model, key in [(m, k) for m in REVIEWERS for k in keys]:
        if not key:
            continue
        try:
            r, text = ag.complete('https://integrate.api.nvidia.com/v1/chat/completions', key, {
                'model': model, 'max_tokens': 4000, 'temperature': 0.2,
                'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': prompt},
                                                         {'type': 'image_url', 'image_url': {'url': sheet}}]}]})
            if r.status_code < 400:
                d = json.loads(text)
                return float(d['score']), [str(f) for f in d.get('fixes') or []][:5]
            print('[code_reel] reviewer HTTP', r.status_code, model, flush=True)
        except Exception as ex:  # noqa
            print('[code_reel] reviewer failed |', model, str(ex)[:150], flush=True)
    return None


def direct_2d(ag, cr, out):
    """script -> visual bible -> storyboard -> per scene: code, run test, look at the picture, improve."""
    start = time.time()
    style = 'cartoon-2d'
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
        % (CRAFT, story['title'], numbered), text_field('bible', 200), 4000)
    bible = json.dumps(bible, ensure_ascii=False)[:1200]   # prompts stay small: Groq allows 8000 tokens a minute
    board = ag.ask(
        '%s\nBible: %s\nNarration:\n%s\nStoryboard every line. Screen is 1080 wide, use y 240..1390. For each give: idea (what '
        'the viewer must understand), shot (layout with positions and sizes), camera, beats (at least 3 of {"from":0..1,'
        '"to":0..1,"what":...}), link (how it connects to the previous shot). Neighbouring shots must differ in layout and scale.\n'
        'Return JSON {"shots": [...]} with exactly %d items.' % (CRAFT, bible, numbered, len(lines)), check_board(len(lines)), 8000)
    with open(os.path.join(KITDIR, 'example_2d.js'), encoding='utf-8') as fh:
        example = fh.read()
    api = cr.API_2D + TOON_API
    browser = cr.Browser('2d', style)
    try:
        kit = ag.ask(
            'You write JavaScript for an animated reel.\n%s\nBible: %s\nStoryboard: %s\nWrite only the body of function(x,H) that '
            'returns an object of detailed drawing functions (x,y,scale,...) for the recurring characters and objects, each made '
            'of many shapes with outline and shading. Return JSON {"code": "..."}. No while loops, no Math.random, no comments.'
            % (api, bible, json.dumps(board, ensure_ascii=False)[:2500]), cr.check_code(browser), 8000)
    except SystemExit as ex:
        print('[code_reel] no shared kit |', str(ex)[:200], flush=True)
        kit = 'return {}'
    # scenes get only the names and arguments of the shared helpers, not their long source
    helpers = browser.page.evaluate(
        "c => Object.entries(new Function('x','H',c)(document.getElementById('c').getContext('2d'),{}) || {})"
        ".map(([n,f]) => 'K.' + n + String(f).split(/=>|\\{/)[0].replace(/^[^(]*/, '')).join('; ')", kit)
    scenes, failed = [], 0
    for i, line in enumerate(lines):
        task = (
            'You write JavaScript for scene %d of %d.\n%s\nBible: %s\nShared helpers: %s\nNarration: %s\nStoryboard: %s\n'
            'EXAMPLE of the wanted craft (different topic, do not copy its objects):\n%s\n'
            'First work out the layout with coordinates and the timing of every beat, then write the code. Drive every beat with '
            'T.seg(p,from,to). About 50 to 70 compact lines.\nReturn JSON {"code": "..."}: only the body of function(x,H,t,p,K). '
            'No while loops, no Math.random, no comments.'
            % (i + 1, len(lines), api, bible, helpers[:700], line, json.dumps(board[i], ensure_ascii=False)[:1200], example))
        try:
            code = ag.ask(task, cr.check_code(browser, kit), 8000)
        except SystemExit as ex:
            print('[code_reel] scene %d failed |' % (i + 1), str(ex)[:200], flush=True)
            failed += 1
            scenes.append(None)
            continue
        if time.time() - start < BUDGET:
            try:
                sheet = browser.page.evaluate('([k,c]) => window.__sheet(k,c)', [kit, code])
                verdict = review_picture(ag, sheet, line, board[i])
                if verdict:
                    print('[code_reel] scene %d score %s | %s' % (i + 1, verdict[0], '; '.join(verdict[1])[:300]), flush=True)
                if verdict and verdict[0] < 8 and verdict[1]:
                    better = ag.ask(task + '\n\nYOUR CURRENT CODE:\n' + code + '\n\nA director saw the rendered frames. Apply '
                                    'these fixes, keep what works:\n- ' + '\n- '.join(verdict[1]), cr.check_code(browser, kit), 8000)
                    again = review_picture(ag, browser.page.evaluate('([k,c]) => window.__sheet(k,c)', [kit, better]), line, board[i])
                    if not again or again[0] >= verdict[0]:
                        code = better
            except (SystemExit, Exception) as ex:  # noqa
                print('[code_reel] scene %d kept without review |' % (i + 1), str(ex)[:200], flush=True)
        scenes.append(code)
    if failed * 4 > len(scenes):
        raise SystemExit('Too many scenes failed (%d of %d)' % (failed, len(scenes)))
    good = next(s for s in scenes if s)
    for i, s in enumerate(scenes):
        good = s or good
        scenes[i] = good
    os.makedirs(out, exist_ok=True)
    data = {'mode': '2d', 'style': style, 'hook': story['hook'], 'lines': lines, 'kit': kit, 'scenes': scenes}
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


def main():
    sys.path.insert(0, HERE)
    import auto_generate as ag
    import code_reel
    ask, order, build = ag.ask, ag.providers, code_reel.build

    def complete(url, key, body):
        r, text = stream(url, key, body)
        return r, (tidy(text) if r.status_code < 400 else text)

    def better_ask(prompt, check, size, avoid=None):
        if prompt.startswith('Plan the visuals'):
            prompt, size = prompt + BRAINSTORM, 6000
        elif prompt.startswith('You write JavaScript') and 'function(THREE' in prompt:
            prompt = prompt.replace('return {scene, camera, update(t,p){...}}', 'return {subject, background, update(t,p){...}}')
            size = 8000
        return ask(prompt, check, size, avoid)

    def first_then_groq():
        """The FIRST models, Groq, Nemotron 120B, other NVIDIA, OpenRouter."""
        out = order()
        # add a FIRST model that the NVIDIA_TEXT_MODEL variable left out
        keys = [os.environ.get(n) for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3') if os.environ.get(n)]
        for model in FIRST:
            if not any(p[3] == model for p in out):
                out += [('nvidia-key%d' % (i + 1), 'https://integrate.api.nvidia.com/v1/chat/completions', k, model)
                        for i, k in enumerate(keys)]

        def rank(p):
            if p[3] in FIRST:
                return (0, FIRST.index(p[3]))
            if p[0].startswith('groq'):
                return (1, 0)
            if p[0].startswith('nvidia'):
                return (2, next((n for n, m in enumerate(NVIDIA_ORDER) if m in p[3]), len(NVIDIA_ORDER)))
            return (3, 0)
        return sorted(out, key=rank)

    def build_with_toon(data):
        with open(os.path.join(KITDIR, 'toon.js'), encoding='utf-8') as fh:
            toon = fh.read()
        return build(data).replace('const makeKit=', toon + 'const makeKit=', 1)

    ag.complete, ag.ask, ag.providers, code_reel.build = complete, better_ask, first_then_groq, build_with_toon
    code_reel.API_3D = API_3D
    code_reel.API_2D += QUALITY_2D
    out = sys.argv[sys.argv.index('--out') + 1]
    if os.environ.get('STYLE', '').strip() in ('', 'auto', 'cartoon-2d'):
        direct_2d(ag, code_reel, out)
    else:
        code_reel.generate(out)


if __name__ == '__main__':
    main()
