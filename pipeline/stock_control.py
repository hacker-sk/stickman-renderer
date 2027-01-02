"""On top of stock_search.py: package controls. Fields are described in jobs/stock_control.md.
- A scene without narration is kept, as a silent scene with its own footage, cuts and sounds, unless "skip": true.
- A cut can start on a silence ("pause") or at a time ("at"), so footage can change while nothing is said.
- Automatic frames and overlays have a switch; by default they are off once the package asks for any itself.
- A green frame that cannot be found is searched harder, then replaced by a drawn one, with a warning.
- Main footage, cuts and picture layers all take a direct "url" and "start".
- A sound that only has weak matches uses the best scored one instead of staying silent.
Run: python pipeline/stock_control.py jobs/stock.json"""
import re
import shutil
import sys
import wave
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_search as search  # noqa: E402  (installs the earlier layers)
from pipeline import stock_dress as dress  # noqa: E402
from pipeline import stock_timing as timing  # noqa: E402

sync = timing.sync
snd, sv, fx = sync.snd, sync.sv, sync.fx

MARK = '\u2063'  # an invisible "word" that holds a silent scene's place in the timeline
SILENT_SECONDS = 2.5  # a silent scene with no length and no sound
SILENT = {}  # scene number -> seconds or 'auto', plus extra seconds
AUTO = {}  # scene number -> are automatic frames on
MARKS = {}  # (request, clip) -> sound score
NOTED = set()
FRAME_CLIPS = {}  # "green:tv" -> address of the clip to use
WORDS = sync.scene_words
DRAWN_FOR = {'green:tv': 'tv', 'green:phone': 'phone', 'green:billboard': 'post'}


def once(where, what):
    if (where, what) not in NOTED:
        NOTED.add((where, what))
        sv.note(where, what)


def seconds_of(value):
    try:
        return max(0.0, float(value))
    except (TypeError, ValueError):
        return None


def listed(value):
    if not value:
        return []
    return value if isinstance(value, list) else [value]


# ------------------------------------------------------------------ direct addresses
def direct(url, cfg):
    """A candidate for an address the package gave."""
    ext = Path(urlparse(url).path).suffix.lower()
    kind = 'meme' if ext == '.gif' else 'photo' if ext in ('.jpg', '.jpeg', '.png', '.webp') else 'video'
    start = seconds_of(cfg.get('start')) or 0.0
    if start and url.startswith('http'):
        url += '#start=%g' % start  # never sent to the server; keeps two starts of one clip apart
    c = sv.lib.cand('direct', kind, url)
    c.update(start=start, focus=cfg.get('focus') or [0.5, 0.5])
    return c


_find = sync._find


def find_footage(scene, genre, audience, skip, want):
    given = listed(scene.get('url'))
    if given:
        picks = [c for c in (direct(u, scene) for u in given) if sv.download(c)]
        if picks:
            return picks
        sv.note('given address not usable, searched instead', given[0][:80])
        scene.pop('url')  # a copy made by the caller; with the address still there the search would be skipped
    return _find(scene, genre, audience, skip, want)


_spec, _layer_spec = search.spec, search.layer_spec


def spec(scene, genre):
    return None if scene.get('url') else _spec(scene, genre)


def layer_spec(l, line):
    if l.get('url') and l.get('kind') in ('greenscreen', 'overlay'):
        return None
    return _layer_spec(l, line)


_layer = sv.layer_asset


def layer_asset(l, line, audience):
    kind = l.get('kind')
    if l.get('url') and kind in ('image', 'meme', 'reddit', 'greenscreen', 'overlay'):
        c = direct(l['url'], l)
        path = sv.download(c)
        if path:
            if kind == 'overlay':
                return path, 'screen', None, c
            if kind != 'greenscreen':
                return path, 'pip', None, c
            r, g, b = fx.corner_colour(path)
            if not (g > 90 and g > r * 1.35 and g > b * 1.35):
                box = dress.green_box(path)
                if box:
                    r, g, b = box[1]
                else:
                    sv.note('greenscreen', 'no green found in the given clip, standard green removed')
                    r, g, b = 0, 208, 0
            return path, 'key', (r, g, b), c
        sv.note(kind, 'given address not usable: ' + str(l['url'])[:80])
        if not l.get('search'):
            return None
        l = {k: v for k, v in l.items() if k != 'url'}
    return _layer(l, line, audience)


_word_at = sv.word_at


def word_at(words, on, fallback):
    """A layer with "at" starts that many seconds into its scene."""
    if str(on or '').startswith('@'):
        return float(on[1:])
    return _word_at(words, on, fallback)


# ------------------------------------------------------------------ silent scenes
def silent_seconds(n):
    value, extra = SILENT[n]
    if value == 'auto':
        value = timing.sound_length(n, 'end') or SILENT_SECONDS
    return max(0.2, value + extra)


_points = timing.pause_points


def pause_points(words):
    points = _points(words)
    for n in sorted(SILENT):
        points.setdefault(sum(snd.COUNTS[:n]), []).append((n, 'end', silent_seconds(n)))
    for at in points:
        points[at].sort(key=lambda p: p[0])  # scene order; stable, so one scene keeps start, middle, end
    return points


_tts = sv.tts


def tts(text, style, out):
    if not SILENT:
        return _tts(text, style, out)
    real = [w for w in text.split() if w != MARK]
    counts = list(snd.COUNTS)
    snd.COUNTS[:] = [0 if n in SILENT else c for n, c in enumerate(counts)]
    try:
        if real:
            _tts(' '.join(real), style, out)
        else:  # a video with no narration at all
            snd.PAUSE_AT.clear()
            timing.PLACED.clear()
            with wave.open(str(out), 'wb') as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(24000)
                w.writeframes(b'\0\0' * 1200)
            timing.insert(out, [], pause_points([]))
            snd.TIMES[:] = []
        times = list(snd.TIMES)
        if len(times) != len(real):
            lang = 'hi' if re.search('[\u0900-\u097f]', text) else 'en'
            times = snd._word_times(real, fx.probe(out)[2], out, lang)
    finally:
        snd.COUNTS[:] = counts
    merged, i = [], 0
    for n, count in enumerate(counts):
        if n in SILENT:
            spot = timing.PLACED.get((n, 'end'))
            if not spot:
                sv.note('silent scene', 'scene %d: its silence could not be added' % (n + 1))
            start, length = spot or (merged[-1][2] if merged else 0.0, 0.1)
            merged.append((MARK, start, start + length))
        else:
            merged += times[i:i + count]
            i += count
    snd.TIMES[:] = merged


_subtitles = sv.subtitles


def subtitles(words, extra, path, show_captions):
    return _subtitles([w for w in words if w[0] != MARK], extra, path, show_captions)


# ------------------------------------------------------------------ cuts on silences and times
def silent_starts(plan, total):
    """Start of each cut in a silent scene: "seconds" where given, the rest share what is left."""
    given = [seconds_of(c.get('seconds')) for c in plan]
    free = given.count(None)
    share = max(0.3, (total - sum(g for g in given if g is not None)) / free) if free else 0.0
    out, t = [], 0.0
    for g in given:
        out.append(t)
        t += share if g is None else g
    return out


_planned, _words_clip = sync.planned, sync.words_clip


def planned(n, frames, out, looks, hit, transition):
    plan = sync.SCENES[n].get('cuts') or []
    base, total, real = sync.scene_start(n), frames / fx.FPS, WORDS(n)
    shares = silent_starts(plan, total) if n in SILENT else []
    extra, saved = [], []
    for i, c in enumerate(plan):
        at = None
        if not i:
            continue
        if c.get('pause') is not None:
            key = timing.after_key(None if c['pause'] in (True, 'end') else c['pause'])
            spot = timing.PLACED.get((n, key))
            if spot:
                at = spot[0] - base
            else:
                sv.note('cut', 'scene %d cut %d: there is no such silence' % (n + 1, i + 1))
        elif c.get('at') is not None:
            at = seconds_of(c['at'])
        elif shares and (not c.get('on') or c.get('seconds') is not None):
            at = shares[i]
        if at is None:
            continue
        token = 'zzcut%dzz' % i
        spot = base + min(max(0.2, at), max(0.2, total - 0.15))
        extra.append((token, spot, spot))
        saved.append((c, c.get('on')))
        c['on'] = token
    if not extra:
        return _planned(n, frames, out, looks, hit, transition)
    merged = sorted(list(real) + extra, key=lambda w: w[1])
    sync.scene_words = lambda m: merged if m == n else WORDS(m)
    try:
        return _planned(n, frames, out, looks, hit, transition)
    finally:
        sync.scene_words = WORDS
        for c, on in saved:
            c['on'] = on


def words_clip(*args, **kw):
    """On-screen words never include the markers used for timed cuts."""
    now, sync.scene_words = sync.scene_words, WORDS
    try:
        return _words_clip(*args, **kw)
    finally:
        sync.scene_words = now


# ------------------------------------------------------------------ frames
_dressed = sync._shot


def framed(src, kind, frames, out, move='slow_in', focus=(.5, .5), hit=0.3, looks=(), transition='cut'):
    m = re.match(r's(\d+)_', Path(out).name)
    n = int(m.group(1)) if m else None
    asked = [x[6:] for x in looks if x.startswith('frame:')]
    plain = [x for x in looks if x != 'tv' and not x.startswith('frame:')]
    if asked:
        name = asked[-1]  # a cut's own frame wins over its scene's
        if name == 'none':
            return dress._base(src, kind, frames, out, move, focus, hit, plain, transition)
        if name in dress.GREEN and not dress.find(name):
            once(name, 'no clip with a flat, still screen was found, drawn %s frame used' % DRAWN_FOR[name])
            name = DRAWN_FOR[name]
        return _dressed(src, kind, frames, out, move, focus, hit, plain + ['tv', 'frame:' + name], transition)
    if n is None or AUTO.get(n, True):
        return _dressed(src, kind, frames, out, move, focus, hit, looks, transition)
    if n not in sync.PLAN and move == 'punch_in' and (n not in sync.TRIGGERED or hit == 0.0):
        move = 'static'
    return dress._base(src, kind, frames, out, move, focus, hit, plain, transition)


_green_frame = dress.green_frame


def green_frame(key, line, audience):
    if FRAME_CLIPS.get(key):  # looked at here, once the video format is known
        path = sv.download(direct(FRAME_CLIPS[key], {}))
        spot = dress.green_box(path) if path else None
        if spot:
            return path, spot[0], spot[1]
        sv.note('frame_clips', key + ': not a usable green screen clip, searched instead')
    found = _green_frame(key, line, audience)
    if found:
        return found
    thing = dress.GREEN[key]
    for phrase in (thing + ' chroma key', thing + ' green screen mockup', 'green screen ' + thing + ' close up'):
        vids = list({c['url']: c for c in sv.search(phrase, ['video'], set()) if c['kind'] == 'video'}.values())[:12]
        for c in (sv.rank(line, phrase + ' with a flat green area', vids, audience) if vids else [])[:8]:
            path = sv.download(c)
            spot = dress.green_box(path) if path else None
            if spot:
                sync.CREDITS.add((c['provider'] + ': ' + c['credit'] + ' ' + c['page']).strip())
                return path, spot[0], spot[1]
    return None


# ------------------------------------------------------------------ weak sounds are used, not dropped
_score, _choose = snd.score, sync._choose


def score(reqs):
    MARKS.clear()
    MARKS.update(_score(reqs))
    return dict(MARKS)


def broader(queries):
    out = []
    for q in queries:
        words = q.split()
        out += [' '.join(words[-2:]), words[-1] if words else '', words[0] if words else '']
    return [q for q in dict.fromkeys(out) if q and q not in queries][:3]


def choose(reqs):
    _choose(reqs)
    first_row = len(snd.ROWS) - len(reqs)
    for r, req in enumerate(reqs):
        path, cand = snd.PICKED.get(req['id'], (None, None))
        clips = req.get('clips') or []
        marked = [(MARKS[(r, k)], k) for k in range(len(clips)) if (r, k) in MARKS]
        try:
            if marked and max(marked)[0] < snd.MIN_SCORE:
                mark, k = max(marked)
                new, new_cand = clips[k]
                how = 'best available, score %.0f/10' % mark
            elif not path:
                wider = broader(req['queries'])
                more = clips or (snd.shortlist(dict(req, queries=wider), set()) if wider else [])
                if not more:
                    sv.note('sound', 'nothing at all found for: ' + req['name'])
                    continue
                new, new_cand = more[0]
                how = 'best available, wider search'
            else:
                continue
            out = sv.TMP / ('best_%02d%s' % (r, Path(new).suffix))
            shutil.copy(new, out)
            if path:
                snd.META.pop(str(path), None)
            snd.META[str(out)] = req
            snd.PICKED[req['id']] = (out, new_cand)
            source = (new_cand['provider'] + ': ' + new_cand['title'][:50].replace('|', ' ')) if new_cand else 'built-in'
            if 0 <= first_row + r < len(snd.ROWS):
                snd.ROWS[first_row + r] = '| %d | %s | %s | %s | %s |' % (req['scene'] + 1, req['role'], req['name'],
                                                                          source, how)
            sv.note('weak sound used, listen before posting', 'scene %d %s: %s' % (req['scene'] + 1, req['name'], how))
        except Exception as e:  # noqa
            sv.note('weak sound', e)


# ------------------------------------------------------------------ read the package
def prepare(pkg):
    SILENT.clear()
    AUTO.clear()
    NOTED.clear()
    FRAME_CLIPS.clear()
    FRAME_CLIPS.update(pkg.get('frame_clips') or {})
    scenes = [s for s in pkg['scenes'] if not s.get('skip')]
    pkg['scenes'] = scenes
    items = [x for s in scenes for x in [s] + list(s.get('cuts') or [])]
    asked = any(x.get('frame') not in (None, '', 'none') for x in items) or any(
        l.get('kind') in ('overlay', 'greenscreen') for s in scenes for l in s.get('layers') or [])
    default = pkg.get('auto_frames')
    default = not asked if default is None else bool(default)
    for n, s in enumerate(scenes):
        AUTO[n] = bool(s.get('auto_frames', default))
        for x in [s] + list(s.get('cuts') or []):
            if x.get('url') and not x.get('search'):  # used only if the address fails
                words = str(s.get('narration') or '').split()[:5]
                x['search'] = [str(x.get('visual') or ' '.join(words) or 'background')]
            if x.get('frame') == 'none':
                x['look'] = list(x.get('look') or []) + ['frame:none']
        for l in s.get('layers') or []:
            at = seconds_of(l.get('at'))
            if at is not None:
                l['on'] = '@%.3f' % at
        if str(s.get('narration') or '').strip():
            continue
        s['narration'] = MARK
        length = s.pop('seconds', s.pop('duration', None))
        each = [seconds_of(c.get('seconds')) for c in s.get('cuts') or []]
        if seconds_of(length) is None:
            length = sum(each) if each and None not in each else 'auto'
        extra = sum(seconds_of(s.pop(k, None)) or 0.0 for k in ('pause_before', 'pause_after'))
        s.pop('pauses', None)
        SILENT[n] = (length if length == 'auto' else seconds_of(length), extra)
        sounds = [{'name': x} if isinstance(x, str) else dict(x) for x in listed(s.get('sfx'))]
        for x in sounds:
            x.setdefault('at', 'pause')
        s['sfx'] = sounds
        beds = [{'name': x} if isinstance(x, str) else dict(x) for x in listed(s.get('ambience'))]
        for x in beds:
            x.setdefault('pause', 'through' if x.get('scenes') else 'only')
        if beds:
            s['ambience'] = beds if len(beds) > 1 else beds[0]
    return default


_make = sv.make


def make(pkg, report):
    default = True
    try:
        default = prepare(pkg)
    except Exception as e:  # noqa
        sv.note('package controls', e)
    _make(pkg, report)
    report += ['', 'Automatic frames: %s. Silent scenes: %s' % (
        'on' if default else 'off', ', '.join(str(n + 1) for n in sorted(SILENT)) or 'none')]


sync._find, search.spec, search.layer_spec = find_footage, spec, layer_spec
sync.planned, sync.words_clip, sync._shot = planned, words_clip, framed
dress.green_frame = green_frame
timing.pause_points = pause_points
snd.score, sync._choose = score, choose
sv.layer_asset, sv.word_at, sv.tts, sv.subtitles, sv.make = layer_asset, word_at, tts, subtitles, make

if __name__ == '__main__':
    sv.main()
