"""On top of stock_log.py: background sounds stop with the speech, and a scene gets more visuals when its clips are too
short to cover it, so a short meme is not played again.
Run: python pipeline/stock_fixes.py jobs/stock.json"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_log  # noqa: E402  (installs the earlier layers and the run log)

sync = stock_log.sync
snd, sv, fx = sync.snd, sync.sv, sync.fx
USABLE = 0.8  # cuts end early on a word, so a clip rarely gives its whole length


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

if __name__ == '__main__':
    sv.main()
