"""Variety on top of stock_sync.py: stills, repeated clips and plain backgrounds rotate through drawn frames, green-screen
frames found online and moving overlays. A package can name one with "frame": tv, phone, laptop, polaroid, cinema, post,
green:tv, green:phone or green:billboard (on a scene or a cut). Also: more visuals before a repeat, no long stills,
unmatched sounds land at the line end, pause sounds stop at the next word.
Run: python pipeline/stock_dress.py jobs/stock.json"""
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_director as director  # noqa: E402
from pipeline import stock_sync as sync  # noqa: E402  (installs the earlier layers)

snd, sv, fx = sync.snd, sync.sv, sync.fx
DRAWN = ['tv', 'phone', 'laptop', 'polaroid', 'cinema', 'post']
GREEN = {'green:tv': 'tv screen', 'green:phone': 'smartphone', 'green:billboard': 'billboard'}
OVER = {'overlay:light': 'light leak', 'overlay:dust': 'floating dust particles', 'overlay:bokeh': 'bokeh lights'}
ORDER = ['green:tv', 'phone', 'overlay:light', 'polaroid', 'green:billboard', 'laptop', 'overlay:dust', 'cinema',
         'green:phone', 'post', 'overlay:bokeh', 'tv']
FOUND, SHOWN, TURN, FRAME = {}, [], [0], ['tv']


# ------------------------------------------------------------------ drawn frames
_tv_frame = director.tv_frame


def frame_png():
    """(png with a clear hole, x, y, width, height) for the frame in FRAME[0]."""
    name = FRAME[0]
    if name == 'tv':
        return _tv_frame()
    from PIL import Image, ImageDraw
    W, H = fx.W, fx.H
    sw, sh = {'phone': (.70, .68), 'laptop': (.62, .64), 'polaroid': (.54, .62), 'cinema': (.70, .64),
              'post': (.56, .60)}[name]
    sw, sh = int(W * sw) // 2 * 2, int(H * sh) // 2 * 2
    x, y = (W - sw) // 2, (H - sh) // 2 - (H // 30 if name != 'post' else 0)
    path = sv.TMP / ('frame_%s_%d.png' % (name, W))
    if not path.exists():
        u = min(W, H) // 100
        back = {'phone': (36, 52, 92), 'laptop': (52, 38, 70), 'polaroid': (126, 92, 62), 'cinema': (10, 8, 10),
                'post': (222, 92, 76)}[name]
        im = Image.new('RGBA', (W, H), back + (255,))
        d = ImageDraw.Draw(im)
        box = (x, y, x + sw, y + sh)
        if name == 'phone':
            d.rounded_rectangle((x - 9 * u, y - 3 * u, x + sw + 9 * u, y + sh + 3 * u), 9 * u, fill=(16, 16, 18, 255),
                                outline=(150, 150, 160, 255), width=u // 2 + 1)
            d.rounded_rectangle((x - 6 * u, y + sh // 2 - 9 * u, x - 3 * u, y + sh // 2 + 9 * u), u, fill=(48, 48, 54, 255))
        elif name == 'laptop':
            d.rounded_rectangle((x - 3 * u, y - 3 * u, x + sw + 3 * u, y + sh + 3 * u), 3 * u, fill=(24, 24, 28, 255))
            low = y + sh + 3 * u
            d.polygon([(x - 3 * u, low), (x + sw + 3 * u, low), (x + sw + 13 * u, low + 9 * u), (x - 13 * u, low + 9 * u)],
                      fill=(178, 180, 188, 255))
            d.rounded_rectangle((W // 2 - 8 * u, low, W // 2 + 8 * u, low + 2 * u), u, fill=(130, 132, 140, 255))
        elif name == 'polaroid':
            d.rectangle((x - 4 * u, y - 4 * u, x + sw + 4 * u, y + sh + 14 * u), fill=(246, 242, 232, 255))
            for cx, cy, lean in ((x - 2 * u, y - 2 * u, -1), (x + sw + 2 * u, y - 2 * u, 1)):
                d.polygon([(cx - 8 * u, cy + lean * 3 * u), (cx + 6 * u, cy - lean * 6 * u),
                           (cx + 8 * u, cy - lean * 2 * u), (cx - 6 * u, cy + lean * 7 * u)], fill=(232, 210, 140, 215))
        elif name == 'cinema':
            for i in range(6):
                shade = (150 - (i % 2) * 45, 18, 24, 255)
                d.rectangle((i * x // 6, 0, (i + 1) * x // 6, H), fill=shade)
                d.rectangle((W - (i + 1) * x // 6, 0, W - i * x // 6, H), fill=shade)
            for cx in range(6 * u, W, 16 * u):  # heads of the audience
                d.ellipse((cx - 5 * u, H - 9 * u, cx + 5 * u, H + u), fill=(2, 2, 3, 255))
                d.ellipse((cx - 9 * u, H - 3 * u, cx + 9 * u, H + 9 * u), fill=(2, 2, 3, 255))
        else:  # post
            top, low = y - 11 * u, y + sh + 11 * u
            d.rounded_rectangle((x - 3 * u, top, x + sw + 3 * u, low), 4 * u, fill=(255, 255, 255, 255))
            d.ellipse((x, top + 2 * u, x + 7 * u, top + 9 * u), fill=(70, 120, 220, 255))
            for row, long in ((3, 24), (6, 15)):
                d.rounded_rectangle((x + 9 * u, top + row * u, x + (9 + long) * u, top + (row + 2) * u), u,
                                    fill=(190, 192, 200, 255))
            hx, hy = x + 3 * u, y + sh + 5 * u
            d.ellipse((hx - 2 * u, hy - 2 * u, hx, hy), fill=(230, 40, 70, 255))
            d.ellipse((hx, hy - 2 * u, hx + 2 * u, hy), fill=(230, 40, 70, 255))
            d.polygon([(hx - 2 * u, hy - u), (hx + 2 * u, hy - u), (hx, hy + 2 * u)], fill=(230, 40, 70, 255))
            d.rounded_rectangle((x + 8 * u, hy - u, x + 30 * u, hy + u), u, fill=(190, 192, 200, 255))
        d.rectangle(box, fill=(0, 0, 0, 0))
        im.save(path)
    return path, x, y, sw, sh


director.tv_frame = frame_png


# ------------------------------------------------------------------ green-screen frames from the libraries
def green_box(path):
    """((x, y, w, h), colour) of a flat green screen that stays put, else None."""
    W, H = fx.W // 8, fx.H // 8
    dur = fx.probe(path)[2]
    boxes, colours = [], []
    for part in (0.1, 0.5, 0.85):
        p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(round(dur * part, 2)), '-i', str(path), '-frames:v',
                            '1', '-vf', 'scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d' % (W, H, W, H),
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, timeout=60)
        if len(p.stdout) < W * H * 3:
            return None
        a = np.frombuffer(p.stdout[:W * H * 3], dtype=np.uint8).reshape(H, W, 3).astype(np.float32)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        mask = (g > 90) & (g > r * 1.35) & (g > b * 1.35)
        if not 0.10 < mask.mean() < 0.80:
            return None
        ys, xs = np.nonzero(mask)
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        if mask[box[1]:box[3], box[0]:box[2]].mean() < 0.85:
            return None  # not a screen: the green is a shape or a whole backdrop
        boxes.append(box)
        colours.append(np.median(a[mask], axis=0))
    if np.ptp(np.array(boxes), axis=0).max() > 4:
        return None  # the screen moves
    x0, y0, x1, y1 = (int(v) * 8 for v in boxes[1])
    x0, y0 = max(0, x0 - 8), max(0, y0 - 8)
    x1, y1 = min(fx.W, x1 + 8), min(fx.H, y1 + 8)
    return (x0, y0, (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2), tuple(int(v) for v in colours[1])


def green_frame(key, line, audience):
    phrase = GREEN[key] + ' green screen'
    found = sv.search(phrase, ['video'], set()) + sv.search(phrase, ['archive'], set())
    vids = list({c['url']: c for c in found if c['kind'] == 'video'}.values())[:12]
    for c in (sv.rank(line, phrase + ' with a flat green area', vids, audience) if vids else [])[:4]:
        path = sv.download(c)
        spot = green_box(path) if path else None
        if spot:
            sync.CREDITS.add((c['provider'] + ': ' + c['credit'] + ' ' + c['page']).strip())
            return path, spot[0], spot[1]
    return None


def find(key):
    """A green frame or an overlay, searched once per run. None = not available."""
    if key not in FOUND:
        line, audience = 'a light comedy video', sync.CTX[1] or 'any viewers'
        try:
            if key in GREEN:
                FOUND[key] = green_frame(key, line, audience)
            else:
                got = sv.layer_asset({'kind': 'overlay', 'search': OVER[key]}, line, audience)
                FOUND[key] = got[0] if got else None
        except Exception as e:  # noqa
            sv.note(key, e)
            FOUND[key] = None
    return FOUND[key]


def into_green(inner, found, out, frames, transition):
    path, (x, y, w, h), (r, g, b) = found
    graph = ('[0:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,pad=%d:%d:%d:%d[s];'
             '[1:v]fps=%d,scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,'
             'chromakey=0x%02x%02x%02x:0.16:0.08,despill=type=green[f];[s][f]overlay=0:0'
             % (w, h, w, h, fx.W, fx.H, x, y, fx.FPS, fx.W, fx.H, fx.W, fx.H, r, g, b))
    if fx.TRANSITIONS.get(transition):
        graph += ',' + fx.TRANSITIONS[transition]
    loop = ['-ignore_loop', 0] if 'gif' in fx.probe(path)[3] else ['-stream_loop', -1]
    fx.ff('-i', inner, *loop, '-i', path, '-filter_complex', graph + ',format=yuv420p', '-frames:v', frames, *fx.ENC, out)


def choose_dress(plain):
    """The next one in the rotation that is available. A plain background takes only overlays."""
    for _ in range(len(ORDER)):
        key = ORDER[TURN[0] % len(ORDER)]
        TURN[0] += 1
        if plain and key not in OVER:
            continue
        if key in DRAWN or find(key):
            return key
    return None if plain else 'tv'


_base = sync._shot


def dressed(src, kind, frames, out, move='slow_in', focus=(.5, .5), hit=0.3, looks=(), transition='cut'):
    m = re.match(r's(\d+)_', Path(out).name)
    asked = next((x[6:] for x in looks if x.startswith('frame:')), None)
    framed = 'tv' in looks
    looks = [x for x in looks if x != 'tv' and not x.startswith('frame:')]

    def plain_shot(target, extra=(), trans=transition):
        _base(src, kind, frames, target, move, focus, hit, looks + list(extra), trans)

    if not m:
        return plain_shot(out, ['tv'] if framed else [])
    n = int(m.group(1))
    # zoom only for a trigger word; a repeat or a still gets a frame or an overlay instead
    if n not in sync.PLAN and move == 'punch_in' and (n not in sync.TRIGGERED or hit == 0.0):
        move, framed = 'static', True
    still = src is not None and fx.is_still(fx.probe(src)[3])
    key = asked if asked in DRAWN or (asked in GREEN and find(asked)) else None
    if not key and (framed or still or src is None):
        key = choose_dress(src is None)
    if not key:
        return plain_shot(out)
    SHOWN.append(key)
    if key in DRAWN:
        FRAME[0] = key
        return plain_shot(out, ['tv'])
    inner = Path(str(out) + '.dress.mp4')
    try:
        if key in GREEN:
            plain_shot(inner, trans='cut')
            into_green(inner, find(key), out, frames, transition)
        else:
            plain_shot(inner)
            sync.composite(inner, [{'path': find(key), 'mode': 'screen', 't0': 0.0, 't1': frames / fx.FPS,
                                    'loop': True}], out, frames)
    except Exception as e:  # noqa
        sv.note(key, e)
        plain_shot(out)


sync._shot = dressed


# ------------------------------------------------------------------ another visual before a repeat
_find = sv.find_assets


def find_assets(scene, genre, audience, skip, want):
    picks = _find(scene, genre, audience, skip, want)
    n = sync.INDEX.get(id(scene))
    if not picks or n is None or n in sync.PLAN or scene.get('cuts'):
        return picks
    words = sync.scene_words(n)
    if not words:
        return picks
    end = sync.scene_start(n + 1) if n + 1 < len(snd.COUNTS) else words[-1][2] + 0.6
    if len(sync.PICKS) < math.ceil((end - sync.scene_start(n)) / 2.2):
        used = skip | {p['url'] for p in sync.PICKS}
        other = sync.stand_in(scene, scene['narration'], genre, audience, used) or {}
        sync.PICKS.extend(p for p in other.get('picks') or [] if p['url'] not in used)
    return picks


sv.find_assets = find_assets


# ------------------------------------------------------------------ no long stills inside cuts
def clips_for(entry, spare, taken, need):
    """As in stock_sync, but a still never takes more than MAX_STILL while another visual can follow."""
    own = entry.get('picks') or []
    out, left = [], need
    for i, pick in enumerate(own + spare):
        if left <= 0.01:
            break
        if i and (pick['url'] in sync.SEEN[0] or pick['url'] in taken):
            continue
        path = sync.download(pick)
        if not path:
            continue
        _, _, dur, fmt = fx.probe(path)
        still = fx.is_still(fmt) or dur <= 0
        if still:
            take = min(left, sync.MAX_STILL)
        else:
            take = left if dur >= left - sync.HOLD else max(sync.MIN_SHOT, dur)
        if left - take < sync.MIN_SHOT:
            take = left
        out.append((path, take, still, pick.get('focus') or (.5, .5), pick['kind']))
        left -= take
        sync.SEEN[0].add(pick['url'])
        sync.CREDITS.add((pick['provider'] + ': ' + pick['credit'] + ' ' + pick['page']).strip())
    return out, max(0.0, left)


_visuals = sync.visuals


def visuals(*args):
    """A still that still has to last is split, so each part gets its own frame or overlay."""
    out = []
    for show in _visuals(*args):
        path, take, still = show[:3]
        k = math.ceil(take / 2.4) if path and still and take > 2.6 else 1
        out += [(path, take / k) + tuple(show[2:])] * k
    return out


sync.clips_for, sync.visuals = clips_for, visuals


# ------------------------------------------------------------------ sounds
_mix = snd._mix


def mix(voice, items, out):
    for path, _, _ in items:
        req = snd.META.get(str(path))
        words = sync.scene_words(req['scene']) if req else []
        if not words:
            continue
        if req.get('on') and snd.find_word(words, req['on']) is None:
            req['on'] = None  # unmatched: lands as the line ends
        following = sync.scene_words(req['scene'] + 1)
        if req.get('at') == 'pause' and req['scene'] in snd.PAUSE_AT and following:
            req['dur'] = max(0.4, following[0][1] - words[-1][2] - 0.05)
    return _mix(voice, items, out)


snd._mix = mix


# ------------------------------------------------------------------ hooks
_make = sv.make


def make(pkg, report):
    for s in pkg['scenes']:
        for x in [s] + list(s.get('cuts') or []):
            name = x.get('frame')
            if name in DRAWN or name in GREEN:
                x['look'] = list(x.get('look') or []) + ['tv', 'frame:' + name]
                x['frame'] = None
    _make(pkg, report)
    if SHOWN:
        report += ['', 'Frames and overlays: ' + ', '.join('%s x%d' % (k, SHOWN.count(k)) for k in dict.fromkeys(SHOWN))]


sv.make = make

if __name__ == '__main__':
    sv.main()
