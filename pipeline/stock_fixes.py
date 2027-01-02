"""On top of stock_log.py: background sounds stop with the speech and play once (never looped), text pop-ups become
animated banners, and a scene gets more visuals when its clips are too short to cover it, so a short meme is not played
again.
Run: python pipeline/stock_fixes.py jobs/stock.json"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_director as director  # noqa: E402
from pipeline import stock_log  # noqa: E402  (installs the earlier layers and the run log)
from pipeline import stock_text  # noqa: E402

sync = stock_log.sync
snd, sv, fx = sync.snd, sync.sv, sync.fx
USABLE = 0.8  # cuts end early on a word, so a clip rarely gives its whole length
BED_WANT = 8  # background clips shorter than this many seconds rank lower when searching
STAMPS = [0]


# ------------------------------------------------------------------ background sounds
def window(bed):
    """(start, end): from `on` (or the first word) to `until`, `dur` or the last word of its scenes. At most
    BED_SECONDS long, and never into a pause."""
    first = bed['scene']

    def said(scenes):
        return [w for n in range(first, min(first + scenes, len(snd.COUNTS))) for w in sync.scene_words(n)]

    words, reach = said(bed['span']), said(snd.BED_SCENES)  # `until` and `dur` may run past the counted scenes
    if not words:
        return 0.0, 0.0
    at = 0
    if bed.get('on'):
        found = snd.find_word(words, bed['on'])
        if found is None:
            sv.note('trigger word not found', bed['on'])
        else:
            at = found
    start = max(0.0, words[at][1] - 0.15)
    end = words[-1][2] + 0.35
    if bed.get('until'):
        found = snd.find_word(reach[at:], bed['until'])
        if found is None:
            sv.note('trigger word not found', bed['until'])
        else:
            end = reach[at + found][2] + 0.35
    elif bed.get('dur'):
        end = min(reach[-1][2] + 0.35, start + float(bed['dur']))
    end = min(end, start + snd.BED_SECONDS)
    return start, min([end] + [t for t in snd.PAUSE_AT.values() if t > start + 0.5])


def once(a, length):
    """A clip shorter than its phrase plays one time and fades out. It is never repeated to fill the time."""
    a = a[:length].copy()
    if len(a) < length:
        fall = min(len(a) // 3, snd.RATE // 2)
        if fall:
            a[len(a) - fall:] *= np.linspace(1, 0, fall, dtype=np.float32)
    return np.pad(a, (0, length - len(a)))


_fit, _score = snd.fit, snd.score


def fit(c, query, bed):
    """Longer background clips are shortlisted first."""
    score = _fit(c, query, bed)
    if bed and 0 < c['seconds'] < BED_WANT:
        score -= 1.5 * (1 - c['seconds'] / BED_WANT)
    return score


def score(reqs):
    """Among background clips that already fit, one that covers its phrase wins over a short one."""
    marks = _score(reqs)
    for r, req in enumerate(reqs):
        if req['role'] != 'bed':
            continue
        need = min(snd.BED_SECONDS, 4 * req.get('span', 1))  # a scene runs about 4 seconds
        for k, (path, _) in enumerate(req['clips']):
            mark = marks.get((r, k))
            if mark is None or mark < snd.MIN_SCORE:
                continue
            try:
                have = len(sync.heard_part(snd.polish.samples(path, 40), 0.3)) / snd.RATE
            except Exception as e:  # noqa
                sv.note('background length', e)
                continue
            if have < need:
                marks[(r, k)] = max(snd.MIN_SCORE, mark - 3 * (1 - have / need))
    return marks


# ------------------------------------------------------------------ text pop-ups as animated banners
_asset = sv.layer_asset


def layer_asset(l, line, audience):
    if l.get('kind') != 'stamp':
        return _asset(l, line, audience)
    STAMPS[0] += 1
    out = sv.TMP / ('stamp_%02d.mov' % STAMPS[0])
    stock_text.render(l['text'], out, l.get('dur') or 2.0, fx.W, fx.H, fx.FPS, director.font, l.get('place'),
                      STAMPS[0] - 1)
    return out, 'pip', None, director.CARD


_make = sv.make


def make(pkg, report):
    for s in pkg['scenes']:
        for l in s.get('layers') or []:
            if l.get('kind') == 'text' and l.get('text') and not l.get('symbol') and not l.get('style'):
                place = l.get('pos') if l.get('pos') in ('top', 'center', 'lower') else 'lower'
                l.update(kind='stamp', place=place, pos='full', size=1.0, anim='none')
    _make(pkg, report)


# ------------------------------------------------------------------ one download per file
_download, CACHE = sv.download, {}


def download(c, limit_mb=90):
    path = CACHE.get(c['url'])
    if not (path and Path(path).exists()):
        path = _download(c, limit_mb)
        if path:
            CACHE[c['url']] = path
    return path


download.n = _download.n


# ------------------------------------------------------------------ enough footage for the whole scene
def covers(path):
    return sync.length_of(path)[0] * USABLE


def top_up(n, src, total):
    """Count the seconds the scene's clips can play; search for another visual only if they fall short."""
    first = (sync.DL.get(str(src)) or {}).get('url')
    short = total - covers(src)
    for c in [p for p in sync.PICKS if p['url'] != first]:
        if short <= 0.4:
            return
        path = sv.download(c)
        if path:
            short -= covers(path)
    if short <= 0.4:
        return
    scene = sync.SCENES[n]
    used = set(sync.SEEN[0] if sync.SEEN else ()) | {p['url'] for p in sync.PICKS}
    sv.log('scene %d: clips are %.1f s short, searching for more' % (n + 1, short))
    other = sync.stand_in(scene, scene['narration'], sync.CTX[0], sync.CTX[1], set(used)) or {}
    for c in other.get('picks') or []:
        if short <= 0.4:
            break
        if c['url'] not in used:
            path = sv.download(c)
            if path:
                sync.PICKS.append(c)
                short -= covers(path)


_shot = fx.shot


def shot(src, kind, frames, out, move='slow_in', focus=(.5, .5), hit=0.3, looks=(), transition='cut'):
    m = re.fullmatch(r's(\d+)_0', Path(out).stem)
    if src is not None and m and int(m.group(1)) not in sync.PLAN:
        try:
            top_up(int(m.group(1)), src, frames / fx.FPS)
        except Exception as e:  # noqa
            sv.note('extra footage', e)
    return _shot(src, kind, frames, out, move, focus, hit, looks, transition)


sync.download = sv.download = download
snd.window, fx.shot = window, shot
snd.loop, snd.fit, snd.score = once, fit, score
sv.layer_asset, sv.make = layer_asset, make

if __name__ == '__main__':
    sv.main()
