"""Timing rules on top of stock_sound.py: cuts on spoken words, short clips never looped to fill time, sudden punch zooms
instead of constant slow zooms, sounds landed on words, no dead air. No extra API calls.
Run: python pipeline/stock_sync.py jobs/stock.json"""
import math
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_sound as snd  # noqa: E402  (installs the earlier layers)

sv, fx, polish = snd.sv, snd.fx, snd.polish
RATE = snd.RATE
MAX_SHOT, MAX_STILL, MIN_SHOT = 2.8, 2.0, 0.8
PICKS, SEEN, DL, CUTS, CREDITS = [], [], {}, [], set()
TONE = ['']
DEAD = set()
TRIGGERED = set()  # scenes that name a trigger word, an effect or a move: only these get a zoom on a word
HITS = ('flash', 'bw_hit', 'red_hit', 'invert', 'blur_hit', 'freeze')


# ------------------------------------------------------------------ words
def scene_words(n):
    """[(word, start, end)] of scene n, absolute seconds."""
    first = sum(snd.COUNTS[:n])
    return snd.HEARD[first:first + snd.COUNTS[n]] if n < len(snd.COUNTS) else []


def scene_start(n):
    w = scene_words(n)
    return max(0.0, w[0][1] - 0.1) if n and w else 0.0


# ------------------------------------------------------------------ cuts
def cuts(total, limits, marks, hit, more=None):
    """[(start, end, asset number, pass)]. Ends snap to a spoken word. more() fetches one more asset (it returns that
    asset's limit, or None) and is asked before any clip is used a second time."""
    out, t, i = [], 0.0, 0
    while total - t > 0.01:
        if i >= len(limits) and more:
            extra = more()
            if extra:
                limits.append(extra)
            else:
                more = None
        k, again = i % len(limits), i // len(limits)
        end = t + limits[k]
        if total - end < MIN_SHOT:
            end = total if total - t <= limits[k] + 0.4 else total - MIN_SHOT
        else:
            ok = [m for m in marks if t + MIN_SHOT <= m <= end]
            if ok:
                end = hit if hit in ok else ok[-1]
        out.append((t, end, k, again))
        t, i = end, i + 1
    return out


_find, _download = sv.find_assets, sv.download


def find_assets(scene, genre, audience, skip, want):
    # long lines need more than one good asset, so search on until there are enough
    want = max(want, min(3, math.ceil(len(str(scene.get('narration', '')).split()) / 6)))
    picks = _find(scene, genre, audience, skip, want)
    PICKS[:], SEEN[:] = picks, [skip]
    return picks


def download(c, limit_mb=90):
    path = _download(c, limit_mb)
    if path:
        DL[str(path)] = c
    return path


download.n = _download.n
_shot = fx.shot


def length_of(path):
    """(limit in seconds, is a still picture)."""
    _, _, dur, fmt = fx.probe(path)
    if fx.is_still(fmt) or dur <= 0:
        return MAX_STILL, True
    return max(MIN_SHOT, min(MAX_SHOT, dur)), False


def piece(path, start, seconds, out):
    """`seconds` of a clip from `start`. A clip that runs out holds its last frame instead of starting over."""
    fx.ff('-ss', round(start, 3), '-i', path, '-vf',
          'fps=%d,scale=trunc(iw/2)*2:trunc(ih/2)*2,tpad=stop_mode=clone:stop_duration=%.3f' % (fx.FPS, seconds + 0.2),
          '-t', round(seconds + 0.1, 3), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
          '-pix_fmt', 'yuv420p', out)
    return out


def on_canvas(path, point):
    """An odd-shaped picture is shown whole over a blurred copy, so the point to zoom on moves with it."""
    w, h, _, fmt = fx.probe(path)
    if not fx.is_still(fmt) or not fx.odd_shape(w, h):
        return point
    k = min(fx.BW / w, fx.BH / h)
    return 0.5 + (point[0] - 0.5) * w * k / fx.BW, 0.5 + (point[1] - 0.5) * h * k / fx.BH


def shot(src, kind, frames, out, move='slow_in', focus=(.5, .5), hit=0.3, looks=(), transition='cut'):
    name = Path(out).stem
    if src is None or not name.startswith('s') or '_' not in name:
        return _shot(src, kind, frames, out, move, focus, hit, looks, transition)
    n = int(name[1:].split('_')[0])
    total = frames / fx.FPS
    base = scene_start(n)
    marks = [round(a - base, 3) for _, a, _ in scene_words(n)]
    first = DL.get(str(src)) or {'url': '', 'kind': kind}
    assets = [(src, first.get('kind', kind), focus) + length_of(src)]
    queue = [c for c in PICKS if c['url'] != first['url']]

    def more():
        while queue:
            c = queue.pop(0)
            path = sv.download(c)
            if path:
                assets.append((path, c['kind'], c.get('focus') or (.5, .5)) + length_of(path))
                SEEN[0].add(c['url'])
                CREDITS.add((c['provider'] + ': ' + c['credit'] + ' ' + c['page']).strip())
                return assets[-1][3]
        return None

    word = min(marks, key=lambda m: abs(m - hit)) if marks else hit
    parts, reached, repeats = [], {}, 0
    for j, (a, b, k, again) in enumerate(cuts(total, [assets[0][3]], marks, word, more)):
        path, akind, point, _, still = assets[k]
        size = round(b * fx.FPS) - round(a * fx.FPS)
        if size < 1:
            continue
        need = size / fx.FPS
        keep = [x for x in looks if x != 'tv']
        has_hit = n in TRIGGERED and a <= word < b
        if not has_hit:
            keep = [x for x in keep if x not in HITS]
        inside = [m - a for m in marks if 0.4 < m - a < b - a - 0.3]
        at, how = 0.3, 'static'
        if has_hit:
            # effects fire on the trigger word; a cut landing on it still shows the wide view first, then zooms
            at = max(0.2, word - a)
            # a move the scene asked for is kept; otherwise a sudden zoom on the word
            how = move if move not in ('slow_in', 'slow_out') else 'punch_in'
        elif still and inside:
            at, how = inside[len(inside) // 2], 'punch_in'
        # a clip that has to come back is framed differently: in the TV, then tight
        if 'tv' in looks or (again == 1) or (still and again == 0 and n % 2):
            keep.append('tv')
        elif again > 1:
            at, how = 0.0, 'punch_in'
        part = Path(str(out) + '.%d.mp4' % j)
        try:
            use = path
            if not still:
                dur = fx.probe(path)[2]
                start = reached.get(k, 0.0)
                if k in reached and start + need > dur + 0.4:
                    start, repeats = 0.0, repeats + 1  # nothing new left in this clip
                if start or dur < need:
                    use = piece(path, start, need, Path(str(part) + '.src.mp4'))
                    reached[k] = start + need
                else:
                    reached[k] = need + (dur * 0.25 if dur > need * 3 + 4 else 0.0)  # where fx.shot starts
            elif again:
                repeats += 1
            _shot(use, akind, size, part, how, on_canvas(use, point), at, keep, transition if j == 0 else 'cut')
        except Exception as e:  # noqa
            sv.note('cut scene %d' % (n + 1), e)
            _shot(None, '', size, part)
        parts.append(part)
    sv.concat(parts, out)
    polish.FOCUS[str(out)] = focus
    CUTS.append('- scene %d: %.1f s, %d shots from %d clips%s' % (
        n + 1, total, len(parts), len(assets), ', %d repeated' % repeats if repeats else ''))


_composite = fx.composite


def composite(base, layers, out, frames):
    """A short meme or clip laid on top leaves when it ends instead of looping."""
    ready = []
    for l in layers:
        l = dict(l)
        _, _, dur, fmt = fx.probe(l['path'])
        if l['mode'] in ('pip', 'key') and not fx.is_still(fmt) and dur > 0:
            l['t1'] = min(l['t1'], l['t0'] + max(1.0, dur))
        ready.append(l)
    _composite(base, ready, out, frames)


# ------------------------------------------------------------------ voice: no dead air
def quiet_cut(a, rate, longest=0.45, keep=0.3):
    """Shorten every silent stretch longer than `longest` seconds to `keep`."""
    size = rate // 100
    n = len(a) // size
    if not n:
        return a
    level = np.sqrt((a[:n * size].reshape(n, size).astype(np.float64) ** 2).mean(axis=1))
    silent = level < max(level.max() * 0.02, 1.0)
    out, done, i = [], 0, 0
    while i < n:
        if not silent[i]:
            i += 1
            continue
        j = i
        while j < n and silent[j]:
            j += 1
        if (j - i) / 100 > longest:
            half = int(keep * 50)
            out.append(a[done:(i + half) * size])
            done = (j - half) * size
        i = j
    out.append(a[done:])
    return np.concatenate(out)


_raw_tts = snd._tts


def raw_tts(text, style, out):
    _raw_tts(text, style, out)
    try:
        with wave.open(str(out), 'rb') as w:
            params = w.getparams()
            a = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2')
        a = quiet_cut(a, params.framerate)
        with wave.open(str(out), 'wb') as w:
            w.setparams(params)
            w.writeframes(a.astype('<i2').tobytes())
    except Exception as e:  # noqa
        sv.note('silence trim', e)


def heard_part(a, share=0.1):
    """The clip from its first clearly audible moment to its last."""
    w = polish.windows(a, RATE // 20)
    loud = np.nonzero(w > np.percentile(w, 95) * share)[0]
    return a[loud[0] * (RATE // 20):(loud[-1] + 1) * (RATE // 20)] if len(loud) else a[:0]


def tts(text, style, out):
    """A pause is only as long as the meme sound that fills it."""
    for n, gap in enumerate(snd.PAUSES):
        if not gap:
            continue
        paths = [p for p, r in snd.META.items() if r.get('scene') == n and r.get('at') == 'pause']
        try:
            fill = max([len(heard_part(polish.samples(p, 10))) / RATE for p in paths] or [0.4])
        except Exception:  # noqa
            fill = gap
        snd.PAUSES[n] = min(gap, fill, 2.5)
    snd.tts(text, style, out)


# ------------------------------------------------------------------ effects: landed on the word
def lead_in(a):
    """Seconds before the sound reaches half its peak, at most 0.35."""
    w = polish.windows(a, RATE // 100)
    return min(0.35, float(np.argmax(w >= w.max() * 0.5)) / 100) if w.max() > 0 else 0.0


def mix_effects(voice, items, out):
    if not items:
        return voice
    speech = polish.samples(voice)
    level = polish.voice_level(speech)
    mix = np.pad(speech, (0, RATE))
    for path, at, vol in items:
        req = snd.META.get(str(path)) or {}
        words = scene_words(req['scene']) if 'scene' in req else []
        if words and req.get('at') == 'pause':
            at = words[-1][2] + 0.05
        elif words and not req.get('on'):
            at = max(words[0][1], words[-1][2] - 0.15)
        end = next((b for b in polish.BOUNDS if b > at + 0.05), at + polish.MAX_SOUND)
        try:
            a = polish.prepare(polish.samples(path, 12), level, max(1.6, end - at + 0.8), min(1.5, max(0.3, vol / 0.4)))
        except Exception as e:  # noqa
            sv.note('sound', e)
            continue
        i = max(0, int((at - (0 if req.get('at') == 'pause' else lead_in(a))) * RATE))
        size = max(0, min(len(a), len(mix) - i))
        mix[i:i + size] += a[:size]
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
    return out


# ------------------------------------------------------------------ background sounds
HEAVY = {'symphony', 'orchestra', 'orchestral', 'ending', 'bbc', 'song', 'pack', 'compilation', 'documentary', 'trailer',
         'jump', 'horror', 'scary', 'cinematic'}
_fit, _request, _choose, _openverse = snd.fit, snd.request, snd.choose, snd.openverse


def fit(c, query, bed):
    score = _fit(c, query, bed)
    if bed:
        score -= 1.5 * len((snd.words_of(c['title']) | snd.words_of(c['extra'])) & HEAVY - snd.words_of(query))
    return score


def request(x, role, scene, line, number):
    req = _request(x, role, scene, line, number)
    if req and role == 'bed' and TONE[0]:
        req['want'] += '. ' + TONE[0]
    return req


def choose(reqs):
    _choose(reqs)
    for b in snd.BEDS:
        path, cand = snd.PICKED.get(b['id'], (None, None))
        if not path:
            continue
        try:
            a = heard_part(polish.samples(path, 40), 0.3)
            if len(a) < RATE // 2:
                continue
            new = Path(str(path) + '.trim.wav')
            with wave.open(str(new), 'wb') as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(RATE)
                w.writeframes((np.clip(a, -1, 1) * 32767).astype('<i2').tobytes())
            snd.PICKED[b['id']] = (new, cand)
        except Exception as e:  # noqa
            sv.note('background trim', e)


def openverse(q, bed):
    if 'openverse' in DEAD:
        return []
    try:
        return _openverse(q, bed)
    except Exception as e:  # noqa
        if '429' in str(e):
            DEAD.add('openverse')
        raise


# ------------------------------------------------------------------ Gemini sometimes nests the point to frame
_extract = sv.gemini.extract_json


def extract_json(text):
    j = _extract(text)
    for row in (j.get('scores') or []) if isinstance(j, dict) else []:
        f = row.get('focus') if isinstance(row, dict) else None
        if f is None:
            continue
        while isinstance(f, list) and f and isinstance(f[0], list):
            f = f[0]
        ok = isinstance(f, list) and len(f) >= 2 and all(isinstance(v, (int, float)) for v in f[:2])
        row['focus'] = f[:2] if ok else [0.5, 0.5]
    return j


# ------------------------------------------------------------------ hooks
_make = sv.make


def make(pkg, report):
    if pkg.get('genre') in ('comedy', 'roast'):
        TONE[0] = ('This is a light comedy roast: wants playful, meme-style sound. Serious orchestral, cinematic or '
                   'documentary music scores 0-5 unless asked for')
    for s in pkg['scenes']:
        s['shots'] = 1  # one call per scene; the cuts are planned here
    for n, s in enumerate(x for x in pkg['scenes'] if str(x.get('narration', '')).strip()):
        if (s.get('on') or s.get('fx') or s.get('move') not in (None, 'slow_in', 'slow_out')
                or set(s.get('look') or []) & set(HITS)):
            TRIGGERED.add(n)
    _make(pkg, report)
    if CREDITS:
        with open(sv.OUT / 'credits.txt', 'a', encoding='utf-8') as fh:
            fh.write('\n'.join(sorted(CREDITS)) + '\n')
    if CUTS:
        report += ['', 'Cuts:'] + CUTS


sv.find_assets, sv.download, fx.shot, fx.composite = find_assets, download, shot, composite
snd._tts, snd._mix, snd.fit, snd.request, snd.choose, snd.openverse = raw_tts, mix_effects, fit, request, choose, openverse
sv.tts, sv.gemini.extract_json, sv.make = tts, extract_json, make

if __name__ == '__main__':
    sv.main()
