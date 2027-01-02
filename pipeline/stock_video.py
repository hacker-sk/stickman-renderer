"""Stock video: package JSON -> Gemini voice -> assets from many libraries -> directed shots and layers -> video.
Run: python pipeline/stock_video.py jobs/stock.json. Package fields are described in jobs/stock_guide.md."""
import base64
import json
import math
import os
import random
import re
import subprocess
import sys
import time
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import music_picker  # noqa: E402
import render_hindi  # noqa: E402
from pipeline import align_forced, gemini, voice_patch  # noqa: E402
from pipeline import stock_fx as fx  # noqa: E402
from pipeline import stock_providers as lib  # noqa: E402
from pipeline import stock_web as web  # noqa: E402

OUT = ROOT / 'output'
TMP = ROOT / 'work' / 'stock'
VISION_MODELS = ['gemini-3.5-flash-lite', 'gemini-3.1-flash-lite', 'gemini-2.5-flash']
ERRORS = []
USED = {}  # provider -> times used, so the least used one is offered first

# genre: looks, camera moves, transition, longest shot (seconds)
GENRES = {
    'general': ([], ['slow_in', 'slow_out', 'pan_right'], 'cut', 4.5),
    'history': (['warm', 'vignette'], ['slow_in', 'pan_left', 'slow_out', 'pan_right'], 'fade', 4.5),
    'science': (['vivid'], ['dolly', 'slow_out', 'pan_right'], 'zoom', 4.0),
    'comedy': (['vivid'], ['slow_in', 'punch_in', 'slow_out', 'snap_zoom'], 'whip', 3.0),
    'roast': (['vivid'], ['snap_zoom', 'punch_in', 'shake'], 'flash', 2.5),
    'thriller': (['cold', 'dark', 'vignette', 'grain'], ['dolly', 'slow_in'], 'fade', 4.5),
    'crime': (['dark', 'vignette', 'grain'], ['slow_in', 'pan_left', 'dolly'], 'fade', 4.0),
    'education': ([], ['slow_in', 'slow_out', 'pan_right'], 'zoom', 4.0),
    'what_if': (['vivid', 'vignette'], ['dolly', 'slow_out', 'pulse'], 'glitch', 3.5),
    'compilation': ([], ['slow_in', 'pan_left', 'pan_right'], 'whip', 3.0),
}


def log(*a):
    print('[stock]', *a, flush=True)


def note(where, err):
    ERRORS.append(where + ': ' + lib.redact(err))
    log('warning:', ERRORS[-1])


# ------------------------------------------------------------------ search and choose
def run_lib(item, q):
    fn = item[0]
    try:
        return list(fn(q))[:3]
    except Exception as e:  # noqa
        note(fn.__name__, e)
        return []


def search(q, kinds, skip, source=None, use_web=True):
    fns = []
    for kind in kinds:
        fns += [x for x in lib.LIBS[kind] if (not x[1] or lib.env(x[1])) and x not in fns]
    if source:
        fns = [x for kind in lib.LIBS.values() for x in kind if x[0].__name__.startswith(source)][:1]
    with ThreadPoolExecutor(max_workers=8) as ex:
        lists = list(ex.map(lambda x: run_lib(x, q), fns))
    if source in web.SITES:
        lists = [web.search(source, q)]
    elif use_web and not source:
        for kind, site_kind in (('video', 'video'), ('meme', 'meme')):
            if kind in kinds:
                lists += web.several(site_kind, q)
    lists = [[c for c in l if c['url'] not in skip] for l in lists]
    lists = sorted([l for l in lists if l], key=lambda l: (USED.get(l[0]['provider'], 0), random.random()))
    out = []
    for i in range(3):
        out += [l[i] for l in lists if i < len(l)]
    own = []
    for kind, folder in (('video', 'video'), ('photo', 'image'), ('meme', 'meme'), ('sfx', 'sfx')):
        if kind in kinds and not source:
            own += [c for c in lib.mine(folder, q) if c['url'] not in skip]
    return (own + out)[:9]


def gemini_call(models, body):
    last = ''
    for rnd in range(2):
        for model in models:
            for key in gemini.api_keys():
                try:
                    r = requests.post('https://generativelanguage.googleapis.com/v1beta/models/' + model + ':generateContent',
                                      headers={'x-goog-api-key': key}, json=body, timeout=200)
                except Exception as e:  # noqa
                    last = str(e)
                    continue
                if r.status_code == 200 and (r.json().get('candidates') or [{}])[0].get('content'):
                    return r.json()
                last = model + ' HTTP ' + str(r.status_code) + ' ' + r.text[:120]
                log(last)
                if r.status_code not in (429, 500, 503):
                    break
        time.sleep(20)
    raise RuntimeError('Gemini failed: ' + last)


def thumbnail(c):
    """JPEG/PNG bytes for the vision check. Videos without a preview picture give up one frame."""
    try:
        if c['thumb']:
            r = requests.get(c['thumb'], headers=lib.UA, timeout=30)
            r.raise_for_status()
            mime = r.headers.get('content-type', '').split(';')[0]
            if mime in ('image/jpeg', 'image/png', 'image/webp') and len(r.content) < 3000000:
                return r.content, mime
            src = TMP / 'thumb.bin'
            src.write_bytes(r.content)
        elif c['kind'] in ('video', 'meme'):
            src = c['url']
        else:
            return None
        out = TMP / 'thumb.jpg'
        fx.ff('-i', src, '-frames:v', 1, '-vf', 'scale=640:-2', out)
        return out.read_bytes(), 'image/jpeg'
    except Exception:  # noqa
        return None


def rank(line, wanted, cands, audience, focus_on=''):
    """The candidates that fit, best first, each with the point to frame. [] = none fits."""
    parts, kept = [], []
    for c in cands:
        t = thumbnail(c)
        if t:
            parts += [{'text': 'Candidate ' + str(len(kept)) + ':'},
                      {'inlineData': {'mimeType': t[1], 'data': base64.b64encode(t[0]).decode()}}]
            kept.append(c)
    if not kept:
        return []
    ask = ('Pick assets for one line of a vertical video.\nLine: ' + line + '\nWanted: ' + wanted + '\nAudience: ' + audience +
           '\nReject assets that do not serve the line, carry watermarks, or are low quality. For each good one give the point '
           'to frame as x,y between 0 and 1: the centre of ' + (focus_on or 'the main subject') +
           '. Reply as JSON {"best": [{"i": 0, "focus": [0.5, 0.4]}]}, best first, only good ones.')
    try:
        j = gemini_call(VISION_MODELS, {'contents': [{'parts': [{'text': ask}] + parts}],
                                        'generationConfig': {'responseMimeType': 'application/json'}})
        picks = []
        for b in gemini.extract_json(gemini.response_text(j))['best']:
            i = int(b['i'])
            if 0 <= i < len(kept):
                f = b.get('focus') or [0.5, 0.5]
                picks.append(dict(kept[i], focus=[min(1.0, max(0.0, float(f[0]))), min(1.0, max(0.0, float(f[1])))]))
        return picks
    except Exception as e:  # noqa
        note('vision check (assets used unchecked)', e)
        return kept


def download(c, limit_mb=90):
    try:
        if os.path.isfile(c['url']):  # own file, or one a site's Download button gave
            return Path(c['url'])
        r = requests.get(c['url'], headers=lib.UA, stream=True, timeout=60)
        r.raise_for_status()
        download.n += 1
        path = TMP / ('asset_%03d' % download.n + ('.svg' if c['kind'] == 'icon' else '.bin'))
        size = 0
        with open(path, 'wb') as fh:
            for chunk in r.iter_content(1 << 20):
                size += len(chunk)
                if size > limit_mb << 20:
                    raise RuntimeError('file too big')
                fh.write(chunk)
        if c['kind'] == 'icon':
            import cairosvg
            cairosvg.svg2png(url=str(path), write_to=str(path) + '.png')
            return Path(str(path) + '.png')
        if c['kind'] != 'audio' and not fx.probe(path)[0]:
            raise RuntimeError('not a picture or video')
        return path
    except Exception as e:  # noqa
        note('download ' + c['provider'], e)
        return None


download.n = 0

KINDS = {'auto': ['video', 'photo'], 'video': ['video'], 'image': ['photo'], 'meme': ['meme'], 'art': ['art'],
         'archive': ['archive'], 'space': ['space'], 'color': []}


def find_assets(scene, genre, audience, skip, want):
    typ = str(scene.get('type') or ('archive' if genre == 'history' else 'auto')).lower()
    kinds = KINDS.get(typ, ['video', 'photo'])
    if not kinds:
        return []
    if genre == 'history' and 'art' not in kinds:
        kinds = kinds + ['art']
    queries = scene.get('search') or []
    queries = [queries] if isinstance(queries, str) else queries
    wanted = str(scene.get('visual') or ', '.join(queries))
    picks, fallback = [], None
    plans = [(q, kinds, scene.get('source')) for q in queries] + [(q, ['video', 'photo'], None) for q in queries]
    for q, k, source in plans:
        found = search(q, k, skip | {p['url'] for p in picks}, source)
        if not found:
            continue
        fallback = fallback or found[0]
        picks += rank(scene['narration'], wanted, found, audience, scene.get('focus_on', ''))
        if len(picks) >= want:
            break
    if not picks and fallback:
        note('scene', 'no good match, used the first result for: ' + wanted)
        picks = [fallback]
    return picks


# ------------------------------------------------------------------ layers and sounds
def word_at(words, on, fallback):
    """Seconds (from the scene start) at which the trigger word is spoken."""
    key = re.sub(r'[^\w\u0900-\u097f]', '', str(on or ''))
    if key:
        for w, a, _ in words:
            if key in re.sub(r'[^\w\u0900-\u097f]', '', w):
                return a
        note('trigger word not found', on)
    return fallback


def layer_asset(l, line, audience):
    """(path, mode, key colour, asset) for a picture layer, or None."""
    kind = l.get('kind')
    q = str(l.get('search') or '')
    if kind in ('greenscreen', 'overlay'):
        phrase = q + (' green screen' if kind == 'greenscreen' else ' black background')
        found = []
        for text in (phrase, q):
            found += search(text, ['video'], set(), l.get('source'))
        found += [dict(c, url=c['url']) for c in search(phrase, ['archive'], set())]
        for c in [x for x in found if x['kind'] == 'video'][:8]:
            path = download(c)
            if not path:
                continue
            r, g, b = fx.corner_colour(path)
            if kind == 'greenscreen' and g > 90 and g > r * 1.35 and g > b * 1.35:
                return path, 'key', (r, g, b), c
            if kind == 'overlay' and max(r, g, b) < 45:
                return path, 'screen', None, c
        note(kind, 'no usable clip for: ' + q)
        return None
    if l.get('url'):
        picks = [lib.cand('direct', 'meme', l['url'])]
    elif kind == 'emoji':
        picks = [lib.emoji(l['emoji'])]
    elif kind == 'memegen':
        picks = [lib.memegen(l.get('template'), l.get('lines') or [])]
    elif kind == 'reddit':
        picks = rank(line, q or 'a funny meme that fits the line', list(lib.reddit_meme(l.get('subreddit')))[:8], audience)
    elif kind == 'icon':
        picks = list(run_lib((lib.iconify, ''), q))
    else:
        found = search(q, ['photo'] if kind == 'image' else ['meme'], set(), l.get('source'))
        if not found and kind != 'image':
            found = list(run_lib((lib.iconify, ''), q))
        picks = found if found and found[0]['kind'] == 'icon' else rank(line, q, found, audience)
    for c in picks[:3]:
        path = download(c)
        if path:
            return path, 'pip', None, c
    note('layer', 'nothing found for ' + str(kind) + ' ' + q)
    return None


def find_sound(name):
    own = lib.mine('sfx', name)
    if name in fx.SOUNDS and not own:
        out = TMP / (name + '.wav')
        fx.sound(name, out)
        return out, None
    # own files, then the libraries, then the sound sites: the next is tried when a download fails
    for found in (lambda: own, lambda: search(name, ['sfx'], set(), use_web=False),
                  lambda: [c for l in web.several('audio', name, want=3) for c in l]):
        for c in found()[:3]:
            path = download(c, 15)
            if path:
                return path, c
    note('sound', 'not found: ' + name)
    return None, None


# ------------------------------------------------------------------ voice, timing, text
def tts(text, style, out):
    nwords = len(text.split())
    last, spare = '', None  # spare: the closest voice that failed the length check

    def save(pcm):
        with wave.open(str(out), 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(pcm)

    for model in voice_patch.voice_payload()['gemini_models']:
        for _ in range(2):
            try:
                pcm = render_hindi.gemini_tts_audio(text, voice_patch.VOICE_NAME, model, style)
                secs = len(pcm) / 48000.0
                if not nwords * 0.18 <= secs <= nwords * 0.8 + 5:
                    off = abs(secs - nwords * 0.4)
                    if secs > 0.5 and (spare is None or off < spare[0]):
                        spare = (off, secs, pcm)
                    raise RuntimeError('voice is %.1f s for %d words' % (secs, nwords))
                save(pcm)
                return
            except Exception as e:  # noqa
                last = str(e)
                log('voice try failed (' + model + '):', last[:160])
                time.sleep(6)
    if spare:
        note('VOICE CHECK FAILED, listen before using', 'used a %.1f s voice for %d words' % (spare[1], nwords))
        save(spare[2])
        return
    raise RuntimeError('No voice: ' + last)


def word_times(words, dur, voice, lang):
    try:
        return align_forced.forced_words(words, dur, str(voice), language=lang, log=log)
    except Exception as e:  # noqa
        note('word timing estimated', e)
        total = float(sum(len(w) + 1 for w in words))
        t, out = 0.0, []
        for w in words:
            step = dur * (len(w) + 1) / total
            out.append((w, t, t + step))
            t += step
        return out


def ts(t):
    return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)


def graphic(l, t0, t1, focus):
    """Pop text, arrow or circle as a subtitle drawing event."""
    cx, cy = fx.POS.get(l.get('pos'), (None, None))
    if cx is None:
        cx, cy = focus if l['kind'] != 'text' else (.5, .3)
    x, y = int(cx * fx.W), int(cy * fx.H)
    pop = '\\fscx40\\fscy40\\t(0,140,\\fscx100\\fscy100)'
    if l['kind'] == 'text':
        body = '{\\an5\\pos(%d,%d)%s}%s' % (x, y, pop, str(l.get('text', '')).replace('\n', '\\N'))
        style = 't'
    elif l['kind'] == 'arrow':
        body = ('{\\an2\\move(%d,%d,%d,%d,0,300)\\1c&H00FFFF&\\bord8\\p1}m 45 0 l 115 0 115 150 160 150 80 250 0 150 45 150'
                % (x, y - 260, x, y - 110))
        style = 'g'
    else:
        body = ('{\\an7\\pos(%d,%d)\\1a&HFF&\\3c&H0000FF&\\bord14\\p1}m 0 -170 b 94 -170 170 -94 170 0 b 170 94 94 170 0 170 '
                'b -94 170 -170 94 -170 0 b -170 -94 -94 -170 0 -170' % (x, y))
        style = 'g'
    return 'Dialogue: 1,%s,%s,%s,%s' % (ts(t0), ts(t1), style, body)


def subtitles(words, extra, path, show_captions):
    head = ('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n'
            'Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\n'
            'Style: c,Noto Sans Devanagari,82,&H00FFFFFF,&H00000000,1,1,6,2,2,80,80,430\n'
            'Style: t,Noto Sans Devanagari,120,&H0000E6FF,&H00000000,1,1,10,3,5,60,60,0\n'
            'Style: g,Noto Sans Devanagari,80,&H0000FFFF,&H00000000,1,1,6,0,5,0,0,0\n\n[Events]\n'
            'Format: Layer,Start,End,Style,Text\n')
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in '.?!\u0964':
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    lines = list(extra)
    if show_captions:
        for i, g in enumerate(groups):
            end = groups[i + 1][0][1] if i + 1 < len(groups) else g[-1][2] + 0.4
            lines.append('Dialogue: 0,' + ts(g[0][1]) + ',' + ts(end) + ',c,' + ' '.join(x[0] for x in g))
    path.write_text(head + '\n'.join(lines) + '\n', encoding='utf-8')


# ------------------------------------------------------------------ self test
def selftest():
    lines = ['## Self-test', '']
    d = TMP / 'test'
    d.mkdir(exist_ok=True)
    vid, pic, green, black, out = d / 'v.mp4', d / 'p.png', d / 'g.mp4', d / 'k.mp4', d / 'o.mp4'
    fx.ff('-f', 'lavfi', '-i', 'testsrc2=s=1280x720:r=30:d=2', '-pix_fmt', 'yuv420p', vid)
    fx.ff('-f', 'lavfi', '-i', 'testsrc2=s=1200x800', '-frames:v', 1, pic)
    fx.ff('-f', 'lavfi', '-i', 'color=c=0x00d000:s=640x360:r=30:d=2', '-pix_fmt', 'yuv420p', green)
    fx.ff('-f', 'lavfi', '-i', 'color=c=black:s=640x360:r=30:d=2', '-pix_fmt', 'yuv420p', black)
    checks = [('move ' + m, lambda m=m: fx.shot(vid, 'video', 20, out, move=m)) for m in fx.MOVES]
    checks += [('look ' + n, lambda n=n: fx.shot(pic, 'photo', 20, out, looks=[n])) for n in list(fx.LOOKS) + ['freeze', 'slowmo']]
    checks += [('transition ' + n, lambda n=n: fx.shot(pic, 'photo', 20, out, transition=n)) for n in fx.TRANSITIONS]
    base = d / 'base.mp4'
    fx.shot(pic, 'photo', 30, base)
    for mode, path, anim in (('pip', pic, 'pop'), ('pip', pic, 'slide'), ('pip', vid, 'float'), ('key', green, 'none'), ('screen', black, 'none')):
        layer = {'path': path, 'mode': mode, 't0': 0.1, 't1': 0.9, 'pos': 'full' if mode == 'key' else 'top', 'anim': anim,
                 'key': (0, 208, 0)}
        checks.append(('layer %s %s' % (mode, anim), lambda layer=layer: fx.composite(base, [layer], out, 30)))
    checks += [('sound ' + n, lambda n=n: fx.sound(n, d / 's.wav')) for n in fx.SOUNDS]
    bad = []
    for name, fn in checks:
        try:
            fn()
        except Exception as e:  # noqa
            bad.append('- FAIL ' + name + ': ' + lib.redact(e))
    lines += ['Effects: %d of %d work.' % (len(checks) - len(bad), len(checks))] + bad + ['', 'Libraries:']
    queries = {'meme': 'laugh', 'sfx': 'boom', 'music': 'calm', 'art': 'horse', 'space': 'moon'}
    seen = set()
    for kind, items in lib.LIBS.items():
        for fn, key in items:
            if fn in seen:
                continue
            seen.add(fn)
            if key and not lib.env(key):
                lines.append('- no key: %s (%s)' % (fn.__name__, key))
                continue
            try:
                found = list(fn(queries.get(kind, 'tiger')))[:3]
                ok = bool(found) and reachable(found[0]['url'])
                lines.append('- %s: %s (%d results%s)' % ('OK' if ok else 'FAIL', fn.__name__, len(found),
                                                          '' if ok or not found else ', file not downloadable'))
            except Exception as e:  # noqa
                lines.append('- FAIL: %s: %s' % (fn.__name__, lib.redact(e)))
    for name, (kind, _, _) in web.SITES.items():
        found = web.search(name, {'audio': 'whoosh', 'meme': 'laugh'}.get(kind, 'ocean'))
        ok = bool(found) and reachable(found[0]['url'])
        why = next((w for w in web.WARNINGS if w.startswith(name + ':')), '')
        lines.append('- %s: web %s (%d results) %s' % ('OK' if ok else 'FAIL', name, len(found), why[:120]))
    for label, url in (('emoji', lib.emoji('\U0001F602')['url']), ('memegen', lib.memegen('fine', ['a', 'b'])['url'])):
        lines.append('- %s: %s' % ('OK' if reachable(url) else 'FAIL', label))
    return lines


def reachable(url):
    try:
        with requests.get(url, headers=lib.UA, stream=True, timeout=30) as r:
            return r.status_code == 200
    except Exception:  # noqa
        return False


# ------------------------------------------------------------------ main
def make(pkg, report):
    scenes = [s for s in pkg['scenes'] if str(s.get('narration', '')).strip()]
    genre = pkg.get('genre') if pkg.get('genre') in GENRES else 'general'
    g_looks, g_moves, g_trans, max_shot = GENRES[genre]
    audience = pkg.get('audience') or ('Indian viewers. When people or homes are shown, prefer clearly Indian people and places; '
                                       'reject clearly non-Indian faces when a person is the main subject.')
    random.seed(pkg.get('title'))
    words = [w for s in scenes for w in s['narration'].split()]
    voice = TMP / 'voice.wav'
    tts(' '.join(words), voice_patch.style_for(pkg.get('voice_style')), voice)
    dur = fx.probe(voice)[2]
    total = dur + 0.6
    lang = 'hi' if re.search('[\u0900-\u097f]', ' '.join(words)) else 'en'
    timed = word_times(words, dur, voice, lang)
    starts, i = [], 0
    firsts = []
    for n, s in enumerate(scenes):
        firsts.append(i)
        starts.append(0.0 if n == 0 else max(starts[-1], timed[i][1] - 0.1))
        i += len(s['narration'].split())
    ends = starts[1:] + [total]

    skip, files, sounds, texts, credits, rows = set(), [], [], [], set(), []
    for n, s in enumerate(scenes):
        start, length = starts[n], ends[n] - starts[n]
        local = [(w, max(0.0, a - start), b - start) for w, a, b in timed[firsts[n]:firsts[n] + len(s['narration'].split())]]
        hit = word_at(local, s.get('on'), length * 0.35)
        want = min(int(s.get('shots') or math.ceil(length / max_shot)), 6)
        got = []
        try:
            candidates = find_assets(s, genre, audience, skip, want)
        except Exception as e:  # noqa
            note('search scene ' + str(n + 1), e)
            candidates = []
        for c in candidates:
            skip.add(c['url'])
            path = download(c)
            if path:
                got.append((path, c))
                USED[c['provider']] = USED.get(c['provider'], 0) + 1
            if len(got) == want:
                break
        got = got or [(None, None)]
        first = round(start * fx.FPS)
        span = max(1, round(ends[n] * fx.FPS) - first)
        parts, at = [], 0
        for k, (path, c) in enumerate(got):
            frames = span * (k + 1) // len(got) - span * k // len(got)
            if frames < 1:
                continue
            here = at / fx.FPS
            owns_hit = here <= hit < here + frames / fx.FPS
            move = s.get('move') if s.get('move') and (owns_hit or len(got) == 1) else g_moves[(n + k) % len(g_moves)]
            looks = list(s.get('look') if s.get('look') is not None else g_looks)
            if owns_hit:
                looks += s.get('fx') or []
            trans = s.get('transition', g_trans) if k == 0 and n else 'cut'
            clip = TMP / ('s%02d_%d.mp4' % (n, k))
            focus = (c or {}).get('focus') or (.5, .5)
            try:
                fx.shot(path, c['kind'] if c else '', frames, clip, move, focus, hit - here if owns_hit else 0.3, looks, trans)
            except Exception as e:  # noqa
                note('render scene ' + str(n + 1), e)
                try:
                    fx.shot(path, '', frames, clip)
                except Exception as again:  # noqa
                    note('render scene ' + str(n + 1) + ', plain background used', again)
                    fx.blank(frames, clip)
            parts.append(clip)
            at += frames
        scene_file = TMP / ('scene_%02d.mp4' % n)
        concat(parts, scene_file)

        layers, names = [], []
        focus = (got[0][1] or {}).get('focus') or (.5, .45)
        for l in s.get('layers') or []:
            try:
                t0 = word_at(local, l.get('on'), 0.2)
                t1 = min(length, t0 + float(l.get('dur') or 2.0))
                if l.get('kind') in ('text', 'arrow', 'circle'):
                    texts.append(graphic(l, start + t0, start + t1, focus))
                    names.append(l['kind'])
                    continue
                try:
                    found = layer_asset(l, s['narration'], audience)
                except Exception as e:  # noqa
                    note('layer', e)
                    found = None
                if found:
                    path, mode, key, c = found
                    layers.append(dict(l, path=path, mode=mode, key=key, t0=t0, t1=t1,
                                       pos=l.get('pos') or ('full' if mode == 'key' else 'top')))
                    names.append('%s from %s' % (l.get('kind'), c['provider']))
                    credits.add((c['provider'] + ': ' + c['credit'] + ' ' + c['page']).strip())
            except Exception as e:  # noqa
                note('layer scene ' + str(n + 1), e)
        if layers:
            try:
                fx.composite(scene_file, layers, TMP / ('layered_%02d.mp4' % n), span)
                scene_file = TMP / ('layered_%02d.mp4' % n)
            except Exception as e:  # noqa
                note('layers scene ' + str(n + 1), e)
        files.append(scene_file)

        wanted = s.get('sfx') or []
        wanted = [wanted] if isinstance(wanted, (str, dict)) else wanted
        for x in wanted:
            try:
                x = {'name': x} if isinstance(x, str) else x
                path, c = find_sound(x.get('name') or x.get('search'))
                if path:
                    sounds.append((path, start + word_at(local, x.get('on'), hit), float(x.get('volume') or 0.4)))
                    if c:
                        credits.add(c['provider'] + ': ' + c['credit'])
                        names.append('sound from ' + c['provider'])
            except Exception as e:  # noqa
                note('sound scene ' + str(n + 1), e)
        assets = [c for _, c in got if c]
        credits.update((c['provider'] + ': ' + c['credit'] + ' ' + c['page']).strip() for c in assets)
        rows.append('| %d | %.1f | %s | %s |' % (n + 1, length, ', '.join(c['provider'] + ' ' + c['kind'] for c in assets) or 'NONE',
                                                 ', '.join(names)))
        log('scene', n + 1, rows[-1])

    concat(files, TMP / 'silent.mp4')
    song = ''
    mixer = SimpleNamespace(HERE=str(ROOT), log=log)
    os.environ['PACKAGE'] = json.dumps(pkg, ensure_ascii=False)
    music = None
    if isinstance(pkg.get('music'), str) and pkg.get('bgm', True):
        for c in search(pkg['music'], ['music'], set(), use_web=False)[:3]:
            music = download(c, 30)
            if music:
                music, song = str(music), c['provider'] + ' ' + c['credit']
                credits.add(song)
                break
    if not music and pkg.get('bgm', True):
        try:
            music_picker.install(mixer)
            music, song = mixer.pick_music(pkg.get('mood'))
        except Exception as e:  # noqa
            note('music', e)
    mixed = TMP / 'mixed.wav'
    sounded = voice
    try:
        sounded = fx.mix_sounds(voice, sounds, TMP / 'voice_sfx.wav')
    except Exception as e:  # noqa
        note('sounds left out', e)
    try:
        music_picker.install(mixer)
        mixer.mix_audio(str(sounded), music, total, str(mixed))
    except Exception as e:  # noqa
        note('final audio mix, plain track used', e)
        mixed = sounded

    def encode(sound, text):
        vf = ['-vf', f"ass={TMP / 'captions.ass'}:fontsdir=/usr/share/fonts/truetype/noto"] if text else []
        fx.ff('-i', TMP / 'silent.mp4', '-i', sound, *vf, '-c:v', 'libx264', '-preset', 'medium', '-crf', 20, '-pix_fmt',
              'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT / 'video.mp4')

    try:
        subtitles(timed, texts, TMP / 'captions.ass', pkg.get('captions', True))
        encode(mixed, True)
    except Exception as e:  # noqa
        note('final video, made again without on-screen text', e)
        try:
            encode(mixed, False)
        except Exception as again:  # noqa
            note('final video, made again with the voice only', again)
            encode(voice, False)
    (OUT / 'credits.txt').write_text('\n'.join(sorted(credits)) + '\n', encoding='utf-8')
    report += ['', '## ' + str(pkg.get('title')), '', 'Length %.1f s, genre %s, music %s' % (total, genre, song), '',
               '| scene | seconds | footage | layers and sounds |', '|---|---|---|---|'] + rows


def concat(parts, out):
    lst = Path(str(out) + '.txt')
    lst.write_text(''.join("file '" + str(p) + "'\n" for p in parts))
    fx.ff('-f', 'concat', '-safe', 0, '-i', lst, '-c', 'copy', out)


def main():
    pkg = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    OUT.mkdir(exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    report = ['# Stock Video, last run', '']
    try:
        if pkg.get('selftest'):
            try:
                report += selftest()
            except Exception as e:  # noqa
                report.append('Self-test crashed: ' + lib.redact(e))
        make(pkg, report)
    except Exception as e:  # noqa
        report += ['', 'RUN FAILED: ' + lib.redact(e)]
        raise
    finally:
        web.close()
        warnings = list(dict.fromkeys(ERRORS + web.WARNINGS))
        report += ['', 'Warnings (%d):' % len(warnings)] + ['- ' + w for w in warnings[:40]]
        (OUT / 'report.md').write_text('\n'.join(report) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
