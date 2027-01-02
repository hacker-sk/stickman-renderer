"""On top of stock_preset.py: fixes from the code audit.
- Green screens and overlays are judged for their green area or black background.
- The broad retry (videos, photos and memes) of a scene goes to Gemini in one request too.
- A genre that turns automatic frames on still leaves them off when the package asks for frames of its own.
- A clip given with "url" and "start" plays from there to its end, not just 6 seconds.
Run: python pipeline/stock_repair.py jobs/stock.json"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_preset as preset  # noqa: E402  (installs the earlier layers)

control, director, sync, sv, fx = preset.control, preset.director, preset.sync, preset.sv, preset.fx
search = control.search
BROAD = ['video', 'photo', 'meme']
NEEDED = {'greenscreen': '%s, with a flat green screen area', 'overlay': '%s on a plain black background'}
GIVEN = {}


# ------------------------------------------------------------------ green screens and overlays
_layer_spec = search.layer_spec


def layer_spec(l, line):
    s = _layer_spec(l, line)
    if s and l.get('kind') in NEEDED:
        s['wanted'] = NEEDED[l['kind']] % s['wanted']
    return s


# ------------------------------------------------------------------ the broad retry, all in one request
def broad_retry(audience, skip):
    empty = [g for queue in search.READY.values() for g in queue if not g['picks']]
    if not empty:
        return
    used = [skip | {c['url'] for c in g['cands']} for g in empty]
    with ThreadPoolExecutor(max_workers=3) as ex:
        first = list(ex.map(lambda g, u: search.first_search(g['queries'], BROAD, u), empty, used))
    retry = []
    for g, u, found in zip(empty, used, first):
        cands, backup = search.pool_for(g['queries'], BROAD, None, u, found)
        if not backup and not g['backup']:  # the backup sites were never tried for this one
            more = list(search.merge([search.backup_search(g['queries'], u)]).values())
            cands = (more + cands)[:search.PER_FOOTAGE]
        retry.append((g, dict(g, cands=cands)))
    sv.log('broad retry: %d footage judged together' % len(retry))
    search.judge([r for _, r in retry], audience)
    for g, r in retry:
        g['picks'], g['broad'] = r['picks'], True


_prepare = search.prepare


def prepare(scene, genre, audience, skip):
    _prepare(scene, genre, audience, skip)
    try:
        broad_retry(audience, skip)
    except Exception as e:  # noqa  each footage then retries on its own
        sv.note('grouped retry', e)


_find = control._find


def find(scene, genre, audience, skip, want):
    s = search.spec(scene, genre)
    queue = search.READY.get(s['key']) if s else None
    if queue and queue[0].get('broad') and not queue[0]['picks']:  # every retry is already done
        queue.pop(0)
        sv.note('scene', 'nothing relevant found, showing words instead: ' + s['wanted'])
        director.words_screen(scene)
        return []
    return _find(scene, genre, audience, skip, want)


# ------------------------------------------------------------------ automatic frames
_settings = preset.settings


def settings(pkg):
    said = pkg.get('auto_frames')
    _settings(pkg)
    if said is None and pkg.get('auto_frames') and 'auto_frames' not in (pkg.get('preset') or {}):
        del pkg['auto_frames']  # stock_control decides: on, unless the package asks for frames itself


# ------------------------------------------------------------------ a given clip keeps its full length
_download = sync._download


def download(c, limit_mb=90):
    if c.get('provider') != 'direct':
        return _download(c, limit_mb)
    path = search._download(c, limit_mb)  # without the 6 second trim
    start = c.get('start') or 0
    if not path or start <= 0 or c.get('kind') != 'video':
        return path
    if (str(path), start) not in GIVEN:
        try:
            begin = min(start, max(0.0, fx.probe(path)[2] - 0.5))
            out = sv.TMP / ('given_%03d.mp4' % len(GIVEN))
            fx.ff('-ss', round(begin, 2), '-i', path, '-an', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264',
                  '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out)
            GIVEN[(str(path), start)] = out
        except Exception as e:  # noqa
            sv.note('given start', e)
            return path
    return GIVEN[(str(path), start)]


search.layer_spec, search.prepare = layer_spec, prepare
control._find, preset.settings, sync._download = find, settings, download

if __name__ == '__main__':
    sv.main()
