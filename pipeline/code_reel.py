#!/usr/bin/env python3
"""Auto reels drawn with code (no image model). Free LLMs (same order and retries as auto_generate.py) write the script and
one small canvas drawing per line; jobs/auto_code_template.html holds everything else. The reel folder is then voiced,
rendered and published by the scripts of the code-video-shorts repo. Used only by .github/workflows/auto_reels_code.yml.

  python pipeline/code_reel.py --out DIR          write index.html, video.json, post.json, story.json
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
ag.HISTORY = os.path.join(ag.ROOT, 'state', 'auto_code_history.json')   # own history
BANNED = re.compile(r'\b(while|import|fetch|window|document|eval|Function|XMLHttpRequest|WebSocket|setTimeout|setInterval)\b|Math\.random|</')
API = '''x is a 2D canvas context, 1080 wide. Draw only between y=240 and y=1390 (captions are drawn outside it). The ground is usually near y=1250.
t = seconds since this line started, p = 0..1 progress through the line. Animate with them: something must move all the time.
H helpers:
H.sky(topColor,bottomColor) full background, call it first
H.rect(x,y,w,h,color,radius) H.circle(x,y,r,color) H.ellipse(x,y,rx,ry,color,rotation) H.line(x1,y1,x2,y2,color,width) H.poly([[x,y],...],color)
H.text(string,x,y,size,color) only for a short number or label
H.person(x,feetY,scale,{wear:'kurta'|'saree'|'dhoti',color,face:'happy'|'sad'|'wow',pose:'stand'|'walk'|'point'|'raise',t:t})
H.tree(x,baseY,scale) H.house(x,baseY,scale,color) H.diya(x,y,scale,t) H.stars(count,t) H.cloud(x,y,scale)
H.R(i) fixed random 0..1, H.clamp(v,a,b), H.lerp(a,b,k)'''


class Browser:
    """Runs model-written drawing code inside headless Chromium (sandboxed, no secrets there) to find errors."""

    def __init__(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch()
        self.page = self.browser.new_page()
        self.page.set_content(build({'hook': 'a', 'lines': ['a'], 'scenes': ['']}))
        self.page.wait_for_function('window.__ready === true', timeout=60000)

    def error(self, code):
        return self.page.evaluate('''code => { try {
            const f = new Function('x','H','t','p', code);
            for (const p of [0, 0.5, 1]) { x.save(); x.clearRect(0,0,1080,1920); f(x, H, p*3, p); x.restore(); }
            const d = x.getImageData(0, 240, 1080, 1150).data, seen = new Set();
            for (let i = 0; i < d.length; i += 4000) seen.add(d[i] + ',' + d[i+1] + ',' + d[i+2] + ',' + d[i+3]);
            return seen.size < 4 ? 'the picture is almost empty' : '';
        } catch (e) { return String(e); } }''', code)


def build(data):
    with open(TEMPLATE, encoding='utf-8') as fh:
        return fh.read().replace('/*DATA*/null', json.dumps(data, ensure_ascii=False).replace('<', '\\u003c'), 1)


def check_code(browser):
    def check(d):
        code = str(d.get('code') or '').strip()
        if not 150 <= len(code) <= 6000:
            raise ValueError('code must be 150 to 6000 characters')
        bad = BANNED.search(code)
        if bad:
            raise ValueError('code must not use ' + bad.group(0))
        err = browser.error(code)
        if err:
            raise ValueError(err)
        return code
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
    browser = Browser()
    scenes, failed = [], 0
    for i, line in enumerate(story['lines']):
        try:
            code = ag.ask(
                'You animate one scene of a Hindi reel with JavaScript canvas code.\n%s\n\nTopic: %s\nFull script: %s\nRecurring characters '
                '(keep the same clothes and colors): %s\nDraw line %d: %s\n\nShow exactly what this line says, in a specific place with '
                'foreground and background, large and clear. People are Indian, in Indian places. Draw other things yourself from shapes.\n'
                'Return JSON {"code": "..."} where code is only the body of function(x,H,t,p): plain JavaScript, for loops only (no while), '
                'no Math.random, no comments.'
                % (API, story['title'], ' '.join(story['lines']), json.dumps(story['characters'], ensure_ascii=False), i + 1, line),
                check_code(browser), 3000)
        except SystemExit as ex:
            print('[code_reel] scene %d uses the plain fallback |' % (i + 1), str(ex)[:200], flush=True)
            failed += 1
            code = ("H.sky('#27374d','#c98a5e');H.rect(0,1250,1080,150,'#5b4636');H.tree(200,1250,1.4);H.house(820,1250,1.3);"
                    "H.person(520,1260,1.7,{pose:'point',t:t});H.cloud(150+t*40,420,1)")
        scenes.append(code)
    if failed * 3 > len(scenes):
        raise SystemExit('Too many scenes failed (%d of %d), no video is better than a bad one' % (failed, len(scenes)))
    os.makedirs(out, exist_ok=True)
    write = lambda name, text: open(os.path.join(out, name), 'w', encoding='utf-8').write(text)
    write('index.html', build({'hook': story['hook'], 'lines': story['lines'], 'scenes': scenes}))
    write('video.json', json.dumps({'width': 1080, 'height': 1920, 'fps': 30, 'duration': 60, 'tts': {'language': 'hi-IN'}}))
    write('post.json', json.dumps({'title': story['title'], 'description': story['description']}, ensure_ascii=False))
    write('story.json', json.dumps({'title': story['title'], 'format': str(story.get('format') or '').split(':')[0],
                                    'voice_style': ' '.join(str(story['voice_style']).split())}, ensure_ascii=False))
    print('[code_reel] ready:', genre, '|', story['title'])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out')
    ap.add_argument('--record')
    a = ap.parse_args()
    ag.record(os.path.join(a.record, 'story.json')) if a.record else generate(a.out)
