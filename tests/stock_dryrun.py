"""Offline dry run of Stock Video: the real pipeline code with stand-in Gemini, voice, libraries and website pages.
No keys, no quota, nothing posted. Run: python tests/stock_dryrun.py (writes jobs/stock_dryrun_report.md)"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import traceback
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / 'work' / 'dry_media'
REPORT = ROOT / 'jobs' / 'stock_dryrun_report.md'
CALLS, WANTED = [], []
MODE = {'gemini_down': False, 'empty': False}


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *map(str, a)], check=True)


def media():
    MEDIA.mkdir(parents=True, exist_ok=True)

    def video(name, source, seconds, *extra):
        ff('-f', 'lavfi', '-i', source, *extra, '-t', seconds, '-pix_fmt', 'yuv420p', MEDIA / name)

    video('video.mp4', 'testsrc2=s=1280x720:r=30', 6)
    video('short.mp4', 'testsrc=s=640x360:r=30', 0.9)
    video('long.mp4', 'testsrc2=s=1280x720:r=30', 20)
    video('green.mp4', 'color=c=0x00d000:s=640x360:r=30', 3, '-vf', 'drawbox=x=220:y=120:w=200:h=120:color=white:t=fill')
    video('screen.mp4', 'color=c=0x808080:s=1280x720:r=30', 3, '-vf',
          'drawbox=x=320:y=180:w=640:h=360:color=0x00d000:t=fill')
    video('black.mp4', 'color=c=black:s=640x360:r=30', 3)
    ff('-f', 'lavfi', '-i', 'testsrc2=s=1200x900', '-frames:v', 1, MEDIA / 'photo.jpg')
    ff('-f', 'lavfi', '-i', 'testsrc=s=400x300:r=10', '-t', 1.5, MEDIA / 'meme.gif')
    ff('-f', 'lavfi', '-i', 'sine=f=600:d=1.2', '-ar', 44100, MEDIA / 'sound.wav')


def copy(base, tag):
    """The same stand-in file under its own name, so that each result has its own address."""
    p = MEDIA / ('%s_%08x%s' % (Path(base).stem, zlib.crc32(tag.encode()), Path(base).suffix))
    if not p.exists():
        shutil.copy(MEDIA / base, p)
    return str(p)


# ------------------------------------------------------------------ stand-in Gemini
def answer(parts):
    head = parts[0]['text']
    texts = [p.get('text', '') for p in parts]
    if head.startswith('You choose footage for a video. There are'):
        wanted, rows = {}, []
        for t in texts[1:]:
            g = re.match(r'Group (\w)\. Line:.*?\nWanted picture: (.*?)\n', t, re.S)
            if g:
                wanted[g.group(1)] = g.group(2)
                WANTED.append(g.group(2))
            m = re.fullmatch(r'([A-Z])(\d+):', t)
            if m:
                score = 1 if 'nothing' in wanted.get(m.group(1), '') else 8
                rows.append({'id': t[:-1], 'score': score, 'watermark': False, 'focus': [0.5, 0.5], 'frame': 2})
        CALLS.append('footage groups=%d options=%d' % (len(wanted), len(rows)))
        return {'scores': rows}
    if head.startswith('Choose footage for one line'):
        n = len([t for t in texts if t.startswith('Candidate ')])
        CALLS.append('single rank options=%d' % n)
        score = 1 if 'Wanted picture: nothing' in head else 8
        return {'scores': [{'i': i, 'score': score, 'focus': [0.5, 0.5]} for i in range(n)]}
    if head.startswith('Pick assets for one line'):
        CALLS.append('layer rank')
        return {'best': [{'i': 0, 'focus': [0.5, 0.5]}]}
    if head.startswith('Listen to every clip'):
        rows = [{'r': int(m.group(1)), 'c': int(m.group(2)), 'score': 8}
                for m in (re.fullmatch(r'Request (\d+), clip (\d+):', t) for t in texts) if m]
        CALLS.append('sound score')
        return {'scores': rows}
    if head.startswith('No footage was found'):
        CALLS.append('stand-in ideas')
        return {'ideas': [], 'object': ''}
    CALLS.append('UNKNOWN PROMPT ' + head[:60])
    return {}


class Reply:
    def __init__(self, data, status=200):
        self.data, self.status_code, self.text = data, status, 'stand-in'

    def json(self):
        return {'candidates': [{'content': {'parts': [{'text': json.dumps(self.data)}]}}]}


def post(url, *a, **k):
    if MODE['gemini_down']:
        CALLS.append('refused')
        return Reply({}, 400)
    return Reply(answer(k['json']['contents'][0]['parts']))


class File:
    status_code, headers = 200, {'content-type': 'image/jpeg'}

    def __init__(self, path):
        self.content = Path(path).read_bytes()

    def raise_for_status(self):
        pass


def offline(url, *a, **k):
    import requests
    if str(url).startswith(str(MEDIA)):  # a stand-in preview picture
        return File(url)
    raise requests.ConnectionError('offline dry run')


def voice(text, name, model, style):
    import numpy as np
    rate = 24000
    tone = (np.sin(np.arange(int(rate * 0.3)) * 2 * np.pi * 220 / rate) * 8000).astype('<i2').tobytes()
    return (tone + b'\0\0' * int(rate * 0.1)) * len(text.split())


def timed_words(words, dur, voice_file, language='hi', log=None):
    step = dur / max(1, len(words))
    return [(w, i * step, (i + 0.75) * step) for i, w in enumerate(words)]


# ------------------------------------------------------------------ packages
def S(text, **k):
    return dict(narration=text, **k)


def packages():
    ten = 'one two three four five six seven eight nine ten'
    full = [
        S('the clock strikes twelve and everyone wakes up', search=['clock'], visual='a clock', on='twelve', fx=['flash'],
          sfx=['boom', {'name': 'crowd laugh', 'on': 'wakes'}],
          layers=[{'kind': 'text', 'text': 'HAPPY', 'on': 'twelve'}, {'kind': 'emoji', 'emoji': 'x'}]),
        S('first he runs then he falls and finally he celebrates with friends',
          cuts=[{'search': ['man running'], 'visual': 'a man running'},
                {'on': 'falls', 'search': ['man falling'], 'visual': 'a fall', 'frame': 'tv'},
                {'on': 'celebrates', 'search': ['party'], 'visual': 'a party'}],
          layers=[{'kind': 'overlay', 'search': 'dust'}]),
        S('put an explosion over the office on this line', search=['office'],
          layers=[{'kind': 'greenscreen', 'search': 'explosion'}]),
        S('this line has no footage at all anywhere',
          cuts=[{'search': ['nothing one'], 'visual': 'nothing one'},
                {'on': 'at', 'search': ['nothing two'], 'visual': 'nothing two'}]),
        S('only words on screen here', type='words'),
        {'seconds': 3, 'cuts': [{'search': ['sunrise'], 'seconds': 1.5}, {'search': ['sunset'], 'seconds': 1.5}],
         'sfx': ['drum']},
        S(ten + ' ' + ten + ' ' + ten, url=str(MEDIA / 'long.mp4'), start=5),
        S('many layers appear one after another on this line', search=['desk'],
          layers=[{'kind': 'image', 'search': 'cat'}, {'kind': 'meme', 'search': 'wow'},
                  {'kind': 'sticker', 'search': 'dog'}, {'kind': 'card', 'title': 'Big News', 'search': 'city'},
                  {'kind': 'stamp', 'text': 'BOOM', 'color': 'yellow'},
                  {'kind': 'title', 'text': 'part one', 'number': '01'}, {'kind': 'arrow'}, {'kind': 'circle'}]),
        S('a framed television with rain outside and a pause', search=['rain'], frame='green:tv', ambience='rain',
          pause_after=1),
        S('bare picture with no frame at all', type='image', search=['mountain'], frame='none', move='none'),
        S('a meme reaction for this funny moment', type='meme', search=['shocked']),
    ]
    hindi = [
        S('नया साल आया और सबने नए लक्ष्य बनाए', search=['new year'], pauses=[{'after': 'आया', 'seconds': 0.8}],
          sfx=[{'name': 'ding', 'at': 'pause', 'after': 'आया'}]),
        S('कुछ दिन बाद सब भूल गए।', cuts=[{'search': ['calendar']}, {'on': 'भूल', 'search': ['sleeping']}]),
        S('अब अगले साल फिर से कोशिश होगी।', search=['trying again']),
    ]
    history = [S('%s %s %s %s the end.' % (ten, ten, ten, ten), search=['old map %d' % i],
                 layers=[{'kind': 'text', 'text': 'YEAR', 'on': 'one'}]) for i in range(6)]
    silent = [{'seconds': 2, 'search': ['ocean']}, {'search': ['forest'], 'sfx': ['boom']}]
    return {
        'comedy_all_features': {'title': 'a', 'genre': 'comedy', 'scenes': full},
        'general_hindi_vertical': {'title': 'b', 'genre': 'general', 'format': 'vertical', 'captions': True,
                                   'timing': {'shot_max': 3}, 'scenes': hindi},
        'history_long_narration': {'title': 'c', 'genre': 'history', 'captions': True,
                                   'text': {'color': 'red', 'caption_color': '#FFE600', 'caption_pos': 'top'},
                                   'scenes': history},
        'silent_only': {'title': 'd', 'genre': 'story', 'scenes': silent},
        'gemini_down': {'title': 'e', 'genre': 'comedy', 'scenes': full[:3]},
        'libraries_empty': {'title': 'f', 'genre': 'general', 'scenes': full[:2]},
    }


def shown_at(shot, t, source):
    """The second of `source` that the frame at `t` of `shot` looks most like."""
    import numpy as np

    def frame(path, at):
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(at), '-i', str(path), '-frames:v', '1', '-vf',
                              'scale=320:180,format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.uint8).astype(float)

    seen = frame(shot, t)
    return min((float(np.abs(seen - frame(source, i / 4)).mean()), i / 4) for i in range(76))[1]


# ------------------------------------------------------------------ one scenario, in its own process
def child(name):
    sys.path.insert(0, str(ROOT))
    os.chdir(ROOT)
    os.environ['GEMINI_API_KEY'] = 'dry-run-key-000'
    MODE['gemini_down'] = name == 'gemini_down'
    MODE['empty'] = name == 'libraries_empty'
    import requests
    import render_hindi
    requests.post, requests.get = post, offline
    render_hindi.gemini_tts_audio = voice
    from pipeline import align_forced
    align_forced.forced_words = timed_words
    from pipeline import stock_repair as top
    search, sv, director, snd = top.search, top.sv, top.director, top.preset.snd
    lib, web = sv.lib, sv.web
    if MODE['gemini_down']:
        time.sleep = lambda s: None

    def library(kind):
        def find(q):
            if MODE['empty']:
                return []
            low = q.lower()
            if kind in ('sfx', 'music'):
                bases, got = ['sound.wav'] * 3, 'audio'
            elif 'green screen' in low or 'chroma' in low:
                flat = re.search(r'tv screen|smartphone|billboard', low)
                bases, got = ['screen.mp4' if flat else 'green.mp4'] * 3, 'video'
            elif 'black background' in low or re.search('light leak|dust|bokeh', low):
                bases, got = ['black.mp4'] * 3, 'video'
            elif kind in ('photo', 'art'):
                bases, got = ['photo.jpg'] * 3, 'photo'
            elif kind == 'meme':
                bases, got = ['meme.gif'] * 3, 'meme'
            else:
                bases, got = ['video.mp4', 'long.mp4', 'short.mp4'], 'video'
            paths = [copy(b, '%s %s %d' % (kind, q, i)) for i, b in enumerate(bases)]
            return [lib.cand('stand_' + kind, got, p, p if got == 'photo' else '', 'dry run') for p in paths]
        find.__name__ = 'stand_' + kind
        return find

    for kind in list(lib.LIBS):
        lib.LIBS[kind] = [(library(kind), None)]
    def stand_photo(*a, **k):
        p = copy('photo.jpg', str(a))
        return lib.cand('stand_extra', 'photo', p, p, 'dry run')
    lib.emoji = lib.memegen = stand_photo
    lib.reddit_meme = lambda sub=None: [stand_photo(sub)]
    director.stock_3d.search = lambda q: []
    top._load = lambda url, ext, deadline: ([], [])

    class Page:
        def evaluate(self, js, ext):
            return [{'https://sounds.test/a.mp3': 'dramatic boom hit'}, 'search results']

    web.page = Page
    web.press_download = lambda *a: ''
    snd.myinstants = lambda q, bed: [] if MODE['empty'] else [
        snd.item('myinstants', copy('sound.wav', '%s %d' % (q, i)), q) for i in range(3)]
    snd.freesound = snd.openverse = lambda q, bed: []

    package = ROOT / 'work' / ('dry_%s.json' % name)
    package.write_text(json.dumps(packages()[name], ensure_ascii=False), encoding='utf-8')
    sys.argv = ['stock', str(package)]
    crash, begin = '', time.time()
    try:
        sv.main()
    except BaseException:  # noqa
        crash = traceback.format_exc()[-2500:]
    took = time.time() - begin

    report = (sv.OUT / 'report.md').read_text(encoding='utf-8') if (sv.OUT / 'report.md').exists() else ''
    log = (sv.OUT / 'run_log.txt').read_text(encoding='utf-8') if (sv.OUT / 'run_log.txt').exists() else ''
    video = sv.OUT / 'video.mp4'
    length = top.fx.probe(video)[2] if video.exists() else 0
    out = ['## ' + name, '', 'result: %s, video %.1f s, took %.0f s' % ('CRASH' if crash else 'finished', length, took)]
    if crash:
        out += ['```', crash, '```']
    out += ['Gemini calls: ' + '; '.join(CALLS)]
    checks = {}
    if name == 'comedy_all_features':
        checks = {
            'auto frames off when package names frames': 'Automatic frames: off' in report,
            'cuts and layer in one request': any(re.match(r'footage groups=[4-9]', c) for c in CALLS),
            'broad retry grouped': 'broad retry: 2 footage' in log,
            'green screen asked for': any('flat green screen' in w for w in WANTED),
            'overlay asked for': any('black background' in w for w in WANTED),
            'given clip plays from its start': abs(shown_at(sv.TMP / 's06_0.mp4', 1.0, MEDIA / 'long.mp4') - 6) <= 0.3,
            'given clip not chopped': bool(re.search(r'scene 7: [\d.]+ s, 1 shots from 1 clips(?!,)', report)),
            'photo pictures found': 'nothing found for image' not in report,
        }
        top._load = lambda url, ext, deadline: (['https://sounds.test/a.mp3'], [])
        search.load_logged('https://sounds.test/', 'mp3', 0)
        checks['sound page text read'] = snd.DETAILS.get('https://sounds.test/a.mp3') == 'dramatic boom hit'
    checks['progress shown'] = '[scenes ' in log
    out += ['checks: ' + ', '.join('%s=%s' % (k, 'PASS' if v else 'FAIL') for k, v in checks.items())]
    keep = re.search(r'\| scene \| seconds.*?(?=\nWhere the time went|\Z)', report, re.S)
    out += ['', keep.group(0)[:5000] if keep else 'NO SCENE TABLE']
    warnings = report.split('\nWarnings (')
    out += ['', 'Warnings (' + warnings[1][:3500] if len(warnings) > 1 else 'no warnings section']
    print('\n'.join(out))


def main():
    media()
    REPORT.parent.mkdir(exist_ok=True)
    text = '# Stock Video dry run\n'
    for name in packages():
        shutil.rmtree(ROOT / 'output', ignore_errors=True)
        shutil.rmtree(ROOT / 'work' / 'stock', ignore_errors=True)
        try:
            p = subprocess.run([sys.executable, __file__, name], capture_output=True, text=True, timeout=900)
            at = p.stdout.rfind('## ' + name)
            part = p.stdout[at:] if at >= 0 else '## %s\n\nresult: CRASH before the end (exit %d)\n```\n%s\n```' % (
                name, p.returncode, p.stderr[-2500:])
        except subprocess.TimeoutExpired as e:
            part = '## %s\n\nresult: TIMEOUT after 900 s\n```\n%s\n```' % (name, str(e.stdout)[-2000:])
        text += '\n' + part + '\n'
        REPORT.write_text(text, encoding='utf-8')
        print(part, flush=True)


if __name__ == '__main__':
    child(sys.argv[1]) if len(sys.argv) > 1 else main()
