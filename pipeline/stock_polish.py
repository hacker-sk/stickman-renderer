"""Finishing rules on top of stock_director.py: effects levelled under the voice and kept inside their scene,
picture layers placed by looking at the footage. No API calls: everything is measured on the runner.
Run: python pipeline/stock_polish.py jobs/stock.json"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_director  # noqa: E402,F401  (installs the house style)
from pipeline import stock_video as sv  # noqa: E402

fx = sv.fx
RATE = 44100
UNDER_VOICE_DB = -4   # loudest moment of an effect against the usual level of the voice
MAX_SOUND = 3.0       # seconds
GW, GH = 160, 160
FOCUS = {}            # clip or scene file -> where the subject is (x, y), from the footage check
BOUNDS = []           # second at which each scene ends
SMALL_QUOTA = ('humor_api', 'coverr', 'unsplash', 'giphy')  # dropped for the run once their limit is reached


# ------------------------------------------------------------------ spent quotas
_run_lib = sv.run_lib


def run_lib(item, q):
    """A spent quota is not always "429": Humor API answers 402 and Unsplash can answer 403."""
    found = _run_lib(item, q)
    name = item[0].__name__
    spent = tuple(name + ': ' + code + ' ' for code in ('402', '403', '429'))
    if name in SMALL_QUOTA and name not in stock_director.DEAD and any(e.startswith(spent) for e in sv.ERRORS):
        stock_director.DEAD.add(name)
        sv.log(name, 'limit reached, not used again in this run')
    return found


sv.run_lib = run_lib


# ------------------------------------------------------------------ sound
def samples(path, limit=None):
    cmd = ['ffmpeg', '-loglevel', 'error', '-i', str(path)] + (['-t', str(limit)] if limit else [])
    p = subprocess.run(cmd + ['-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True, check=True, timeout=120)
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def windows(a, size=RATE // 10):
    if len(a) < size:
        a = np.pad(a, (0, size - len(a)))
    n = len(a) // size
    return np.sqrt((a[:n * size].reshape(n, size).astype(np.float64) ** 2).mean(axis=1))


def voice_level(a):
    w = windows(a)
    active = w[w > w.max() * 0.1]
    return float(np.median(active)) if len(active) else 0.1


def prepare(a, voice_rms, room, want=1.0):
    """Start on the first audible moment, sit under the voice, stop with the scene, fade out."""
    short = windows(a, RATE // 100)
    heard = np.nonzero(short > short.max() * 0.1)[0]
    if not len(heard) or short.max() < 1e-4:
        return a[:0]
    a = a[heard[0] * (RATE // 100):]
    a = a[:int(min(MAX_SOUND, max(0.4, room)) * RATE)].copy()
    loud, peak = float(windows(a).max()), float(np.abs(a).max())
    gain = min(voice_rms * 10 ** (UNDER_VOICE_DB / 20) / max(loud, 1e-6) * want, 0.9 / max(peak, 1e-6), 12.0)
    a *= gain
    rise, fall = min(len(a), RATE // 200), min(len(a), RATE // 4)
    a[:rise] *= np.linspace(0, 1, rise, dtype=np.float32)
    a[len(a) - fall:] *= np.linspace(1, 0, fall, dtype=np.float32)
    return a


def mix_sounds(voice, items, out):
    """items: (path, start seconds, volume; 0.4 is normal). Returns the voice track with the sounds added."""
    if not items:
        return voice
    speech = samples(voice)
    level = voice_level(speech)
    mix = np.pad(speech, (0, RATE))
    for path, at, vol in items:
        end = next((b for b in BOUNDS if b > at + 0.05), at + MAX_SOUND)
        try:
            a = prepare(samples(path, 12), level, end - at, min(1.5, max(0.3, vol / 0.4)))
        except Exception as e:  # noqa
            sv.note('sound', e)
            continue
        i = int(at * RATE)
        n = max(0, min(len(a), len(mix) - i))
        mix[i:i + n] += a[:n]
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
    return out


# ------------------------------------------------------------------ layers
def detail(path):
    """How busy each part of the clip is, 0..1 (three frames, squeezed to a square)."""
    dur = fx.probe(path)[2]
    maps = []
    for part in (0.15, 0.5, 0.85):
        p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(round(dur * part, 2)), '-i', str(path), '-frames:v', '1',
                            '-vf', 'scale=%d:%d' % (GW, GH), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                           capture_output=True, timeout=60)
        if len(p.stdout) >= GW * GH:
            g = np.frombuffer(p.stdout[:GW * GH], dtype=np.uint8).reshape(GH, GW).astype(np.float32)
            maps.append(np.abs(np.diff(g, axis=0, prepend=g[:1])) + np.abs(np.diff(g, axis=1, prepend=g[:, :1])))
    if not maps:
        return np.zeros((GH, GW), np.float32)
    m = np.mean(maps, axis=0)
    return np.clip(m / max(float(np.percentile(m, 95)), 1.0), 0, 1)


def covered(a, b):
    """Share of box a that box b hides. Boxes are (left, top, right, bottom), 0..1."""
    w = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    return w * h / max((a[2] - a[0]) * (a[3] - a[1]), 1e-6)


def place(busy, focus, width, aspect):
    """(cx, cy, width) for a layer: inside safe margins, away from the subject and from busy detail."""
    subject = None
    if focus:
        subject = (focus[0] - 0.16, focus[1] - 0.22, focus[0] + 0.16, focus[1] + 0.22)
    best = None
    for scale in (1.0, 0.85, 0.7):
        w = width * scale
        h = w * fx.W / aspect / fx.H
        if h > 0.7:
            w, h = w * 0.7 / h, 0.7
        left, right = 0.04 + w / 2, 0.96 - w / 2
        top, low = 0.06 + h / 2, max(0.06 + h / 2, 0.82 - h / 2)  # the bottom is for headings and captions
        for cx in np.linspace(left, max(left, right), 5):
            for cy in np.linspace(top, low, 4):
                box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                part = busy[max(0, int(box[1] * GH)):int(box[3] * GH) + 1, max(0, int(box[0] * GW)):int(box[2] * GW) + 1]
                cost = (float(part.mean()) if part.size else 0.0) + (1 - scale) * 0.6
                if subject:
                    cost += 2.5 * covered(subject, box)
                if best is None or cost < best[0]:
                    best = (cost, float(cx), float(cy), float(w))
    return best[1:]


_composite = fx.composite


def composite(base, layers, out, frames):
    busy, focus, ready = None, FOCUS.get(str(base)), []
    for i, layer in enumerate(layers):
        l = dict(layer)
        if l['mode'] == 'key' and l.get('pos') in ('auto', 'subject'):
            l['pos'] = 'full'
        elif l['mode'] == 'pip' and l.get('pos') == 'subject':
            spot = focus or (0.5, 0.45)
            fx.POS['on%d' % i] = (min(0.85, max(0.15, spot[0])), min(0.75, max(0.2, spot[1])))
            l['pos'] = 'on%d' % i
        elif l['mode'] == 'pip' and l.get('pos') == 'auto':
            w, h = fx.probe(l['path'])[:2]
            if busy is None:
                busy = detail(base)
            cx, cy, width = place(busy, focus, float(l.get('size') or 0.4), (w / h) if w and h else 1.0)
            fx.POS['auto%d' % i] = (cx, cy)
            l['pos'], l['size'] = 'auto%d' % i, width
        ready.append(l)
    _composite(base, ready, out, frames)


# ------------------------------------------------------------------ hooks
_shot, _concat, _make = fx.shot, sv.concat, sv.make


def shot(src, kind, frames, out, move='slow_in', focus=(.5, .5), hit=0.3, looks=(), transition='cut'):
    _shot(src, kind, frames, out, move, focus, hit, looks, transition)
    if src is not None:
        FOCUS[str(out)] = focus


def concat(parts, out):
    _concat(parts, out)
    if Path(out).name == 'silent.mp4':
        total = 0.0
        BOUNDS.clear()
        for p in parts:
            total += fx.probe(p)[2]
            BOUNDS.append(total)
    elif parts and str(parts[0]) in FOCUS:
        FOCUS[str(out)] = FOCUS[str(parts[0])]


def make(pkg, report):
    for s in pkg['scenes']:
        for l in s.get('layers') or []:
            if l.get('kind') not in ('text', 'arrow', 'circle', 'title') and not l.get('pos'):
                l['pos'] = 'auto'
    _make(pkg, report)


fx.shot, fx.composite, fx.mix_sounds = shot, composite, mix_sounds
sv.concat, sv.make = concat, make

if __name__ == '__main__':
    sv.main()
