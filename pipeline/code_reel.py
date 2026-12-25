#!/usr/bin/env python3
"""Auto reels drawn with code (no image model). Free LLMs (same order and retries as auto_generate.py) write the whole reel
package in pieces: script, visual plan, shared code, then one scene per line (2D canvas or Three.js), each tested in Chromium.
jobs/auto_code_template.html holds only the player and captions. The package is pushed to code-video-shorts, whose Make Reel
workflow voices, renders and publishes it. Used only by .github/workflows/auto_reels_code.yml.

  python pipeline/code_reel.py --out DIR          write index.html, video.json, post.json, package.json, story.json
  python pipeline/code_reel.py --record DIR       remember the title so it is not repeated
"""
import argparse
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_generate as ag  # noqa: E402

TEMPLATE = os.path.join(ag.ROOT, 'jobs', 'auto_code_template.html')
GUIDE = os.path.join(ag.ROOT, 'jobs', 'code_reel')
ag.HISTORY = os.path.join(ag.ROOT, 'state', 'auto_code_history.json')   # own history
BANNED = re.compile(r'\b(while|import|fetch|window|document|eval|Function|XMLHttpRequest|WebSocket|setTimeout|setInterval)\b|Math\.random|</')
API_2D = '''x is a 2D canvas context, 1080 wide. Draw only between y=240 and y=1390 (captions are drawn outside it). The ground is usually near y=1250.
t = seconds since this line started, p = 0..1 progress through the line. Animate with them: something must move all the time.
H helpers:
H.sky(topColor,bottomColor) full background, call it first
H.rect(x,y,w,h,color,radius) H.circle(x,y,r,color) H.ellipse(x,y,rx,ry,color,rotation) H.line(x1,y1,x2,y2,color,width) H.poly([[x,y],...],color)
H.text(string,x,y,size,color) only for a short number or label
H.person(x,feetY,scale,{wear:'kurta'|'saree'|'dhoti',color,face:'happy'|'sad'|'wow',pose:'stand'|'walk'|'point'|'raise',t:t})
H.tree(x,baseY,scale) H.house(x,baseY,scale,color) H.diya(x,y,scale,t) H.stars(count,t) H.cloud(x,y,scale)
H.R(i) fixed random 0..1, H.clamp(v,a,b), H.lerp(a,b,k)'''


API_3D = '''Three.js 0.160 is given as THREE (no imports, no loaders, no textures from files, no TextGeometry). The picture is 1080x1920 portrait; captions cover
the top 12% and the bottom 27%, so keep the subject in the middle. Use PerspectiveCamera(45, 1080/1920, 0.1, 2000), set scene.background,
add lights (HemisphereLight and DirectionalLight), MeshStandardMaterial, groups of primitive shapes, Points for stars or particles.
update(t,p) must set positions from t and p (no accumulating, no clock) and something must move all the time.'''


class Browser:
    """Runs model-written code in headless Chromium (sandboxed, no secrets there) with the real page, to find errors."""

    def __init__(self, mode):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(args=['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        self.page = self.browser.new_page()
        self.html = build({'mode': mode, 'hook': 'a', 'lines': ['a'], 'kit': '', 'scenes': ['']})
        self.page.route('**/*', self.serve)
        self.page.goto('http://reel.local/index.html')
        self.page.wait_for_function('window.__ready === true', timeout=60000)

    def serve(self, route):
        url = route.request.url
        if url == 'http://reel.local/index.html':
            return route.fulfill(body=self.html, content_type='text/html; charset=utf-8')
        if url.startswith('http://reel.local/node_modules/three/build/'):
            return route.fulfill(path=os.path.join(ag.ROOT, 'node_modules', 'three', 'build', url.rsplit('/', 1)[1]),
                                 content_type='text/javascript')
        return route.abort()

    def error(self, kit, code=None):
        return self.page.evaluate('([k, c]) => window.__try(k, c)', [kit, code])


def build(data):
    with open(TEMPLATE, encoding='utf-8') as fh:
        return fh.read().replace('/*DATA*/null', json.dumps(data, ensure_ascii=False).replace('<', '\\u003c'), 1)


def check_code(browser, kit=None):
    """kit=None: the answer is the shared kit itself. Otherwise it is one scene that uses that kit."""
    def check(d):
        code = str(d.get('code') or '').strip()
        if not 100 <= len(code) <= 9000:
            raise ValueError('code must be 100 to 9000 characters')
        bad = BANNED.search(code)
        if bad:
            raise ValueError('code must not use ' + bad.group(0))
        err = browser.error(code) if kit is None else browser.error(kit, code)
        if err:
            raise ValueError(err)
        return code
    return check


def guide():
    """The user's rules and one random example from jobs/code_reel/ (files added there are picked up automatically)."""
    text, samples = '', []
    try:
        with open(os.path.join(GUIDE, 'rules.md'), encoding='utf-8') as fh:
            text = fh.read()[:2500]
        folder = os.path.join(GUIDE, 'examples')
        for name in sorted(os.listdir(folder)):
            if name.endswith(('.js', '.html', '.txt')):
                with open(os.path.join(folder, name), encoding='utf-8') as fh:
                    samples.append(fh.read()[:3500])
    except OSError:
        pass
    if samples:
        text += '\nEXAMPLE of the wanted quality and structure (learn from it, do not copy its topic):\n' + random.choice(samples)
    return text


def check_plan(count):
    def check(d):
        if d.get('mode') not in ('2d', '3d'):
            raise ValueError('mode must be 2d or 3d')
        if not str(d.get('look') or '').strip():
            raise ValueError('missing look')
        if not isinstance(d.get('scenes'), list) or len(d['scenes']) != count:
            raise ValueError('scenes must have exactly %d items' % count)
        return d
    return check


def generate(out):
    genre = random.choice(ag.load(ag.CONFIG, {})['genres'])
    history = ag.load(ag.HISTORY, [])
    used = [h.get('title', '') for h in history][-30:]
    recent = [h['format'] for h in history if h.get('format')][-8:]
    brief = ag.make_brief(genre, used, recent)
    story = ag.ask(
        'Write a Hindi short video script for Instagram Reels and YouTube Shorts. Area: %s.\nDo not repeat: %s.\n%s\n%s\n'
        'TOPIC BRIEF: %s\nReturn JSON with: title, description (ending with a line of hashtags), mood, format (short name of your approach), '
        'hook (short opening line), %s, lines (8 to 18 narration lines of 5 to 12 words, Hindi words in Devanagari, English words in '
        'Latin letters), characters (object: id -> one English sentence on the look; empty object if none).'
        % (genre, '; '.join(used) or 'none yet', ag.rules(), ag.examples(),
           json.dumps(brief, ensure_ascii=False) if brief else 'none, choose a fresh topic', ag.VOICE_BRIEF),
        ag.check_story(False), 4500)
    story = ag.review(story, False)
    lines = story['lines']
    numbered = '\n'.join('%d. %s' % (i + 1, v) for i, v in enumerate(lines))
    plan = ag.ask(
        'Plan the visuals of a vertical reel that is drawn entirely with code.\n%s\nTopic: %s\nNarration lines:\n%s\nCharacters: %s\n'
        'Choose mode "3d" (Three.js: space, earth, machines, scale, inside objects) or "2d" (canvas illustration: people, stories, '
        'history, everyday life). Return JSON {"mode": "2d" or "3d", "look": art direction and color palette, "kit": the objects and '
        'characters that several scenes share, "scenes": [one English description per line: place, objects, camera, what moves]}.'
        % (guide(), story['title'], numbered, json.dumps(story['characters'], ensure_ascii=False)),
        check_plan(len(lines)), 3500)
    mode = plan['mode']
    api = API_3D if mode == '3d' else API_2D
    browser = Browser(mode)
    signature = 'function(THREE)' if mode == '3d' else 'function(x,H)'
    try:
        kit = ag.ask(
            'You write JavaScript for a reel.\n%s\nLook: %s\nShared objects needed: %s\nWrite only the body of %s that returns an '
            'object of small reusable builder functions for these (each scene receives it as K).\nReturn JSON {"code": "..."}. '
            'No while loops, no Math.random, no comments.' % (api, plan['look'], json.dumps(plan.get('kit'), ensure_ascii=False), signature),
            check_code(browser), 4000)
    except SystemExit as ex:
        print('[code_reel] no shared kit |', str(ex)[:200], flush=True)
        kit = 'return {}'
    scenes, failed = [], 0
    for i, line in enumerate(lines):
        if mode == '3d':
            task = ('only the body of function(THREE,K) that builds the scene once and ends with: return {scene, camera, '
                    'update(t,p){...}}. t = seconds since the line started, p = 0..1 progress')
        else:
            task = 'only the body of function(x,H,t,p,K) that draws one frame'
        try:
            scenes.append(ag.ask(
                'You write JavaScript for one scene of a Hindi reel.\n%s\n%s\nTopic: %s\nLook: %s\nShared kit K (source): %s\n'
                'Narration line %d of %d: %s\nScene plan: %s\nShow exactly what the line says, detailed, large and clear.\n'
                'Return JSON {"code": "..."} where code is %s. No while loops, no Math.random, no comments.'
                % (api, guide(), story['title'], plan['look'], kit[:2500], i + 1, len(lines), line,
                   json.dumps(plan['scenes'][i], ensure_ascii=False), task),
                check_code(browser, kit), 4000))
        except SystemExit as ex:
            print('[code_reel] scene %d failed, repeating a neighbour |' % (i + 1), str(ex)[:200], flush=True)
            failed += 1
            scenes.append(None)
    if failed * 4 > len(scenes):
        raise SystemExit('Too many scenes failed (%d of %d), no video is better than a bad one' % (failed, len(scenes)))
    good = next(s for s in scenes if s)
    for i, s in enumerate(scenes):
        good = s or good
        scenes[i] = good
    os.makedirs(out, exist_ok=True)

    def write(name, text):
        with open(os.path.join(out, name), 'w', encoding='utf-8') as fh:
            fh.write(text)

    write('index.html', build({'mode': mode, 'hook': story['hook'], 'lines': lines, 'kit': kit, 'scenes': scenes}))
    write('video.json', json.dumps({'width': 1080, 'height': 1920, 'fps': 30, 'duration': 60, 'tts': {'language': 'hi-IN'}}))
    write('post.json', json.dumps({'title': story['title'], 'description': story['description']}, ensure_ascii=False))
    write('package.json', json.dumps({'name': 'video', 'private': True, 'dependencies': {'three': '0.160.0'} if mode == '3d' else {}}))
    write('story.json', json.dumps({'title': story['title'], 'format': str(story.get('format') or '').split(':')[0]}, ensure_ascii=False))
    print('[code_reel] ready:', mode, '|', genre, '|', story['title'])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out')
    ap.add_argument('--record')
    a = ap.parse_args()
    ag.record(os.path.join(a.record, 'story.json')) if a.record else generate(a.out)
