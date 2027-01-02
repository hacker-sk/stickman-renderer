"""Timing rules on top of stock_sound.py: cuts on spoken words, short clips never looped to fill time, sudden punch zooms
instead of constant slow zooms, sounds landed on words, no dead air.
A package may direct a scene itself (`cuts`, stacked `layers`, several `ambience`): then it is rendered as written.
A visual with no literal footage falls back to: the package's own `fallback`, a metaphor or meme, a 3D object, and
last the spoken words on screen. It is never left blank.
Run: python pipeline/stock_sync.py jobs/stock.json"""
import re
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_3d  # noqa: E402
from pipeline import stock_sound as snd  # noqa: E402  (installs the earlier layers)

sv, fx, polish = snd.sv, snd.fx, snd.polish
RATE = snd.RATE
MAX_SHOT, MAX_STILL, MIN_SHOT = 2.8, 2.0, 0.8
PICKS, SEEN, DL, CUTS, CREDITS = [], [], {}, [], set()
TONE = ['']
DEAD = set()
TRIGGERED = set()  # scenes that name a trigger word, an effect or a move: only these get a zoom on a word
HITS = ('flash', 'bw_hit', 'red_hit', 'invert', 'blur_hit', 'freeze')
SCENES, INDEX, PLAN = [], {}, {}  # narrated scenes, id(scene) -> number, number -> what each planned visual shows
HOLD = 0.6  # the longest a clip's last frame is held while there is other footage to use
GAP = 1.5   # a longer hole than this, with no clip left, gets a stand-in of its own
CTX = ['', '']  # genre, audience
ACCENTS = ('pop', 'ding', 'boom', 'whoosh', 'static', 'heartbeat')  # short hits that belong on the word itself
DUCK = 0.45  # a sound drops to this share of its level while the voice is speaking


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


def footage(cfg, line, genre, audience, skip):
    """The usual scored search for one visual. [] = nothing fits."""
    before = len(sv.ERRORS)
    try:
        picks = _find(dict(cfg, narration=line), genre, audience, skip, 1)
    except Exception as e:  # noqa
        sv.note('search', e)
        return []
    if not picks:  # this run has more to try than a words screen
        sv.ERRORS[before:] = [x for x in sv.ERRORS[before:] if not x.startswith('scene: nothing relevant')]
    return picks


def ideas(line, wanted):
    """([other pictures that say the same thing], one object for a 3D model)."""
    ask = ('No footage was found for one line of a light video.\nLine: ' + line + '\nWanted picture: ' + wanted +
           '\nSuggest 2 other visuals that still put the idea across: a visual metaphor or a well-known meme reaction. '
           'Also name one simple everyday object that stands for the idea, to show as a 3D model. Search phrases are in '
           'English, 2-5 words. Reply as JSON {"ideas": [{"type": "meme", "search": "...", "visual": "..."}], '
           '"object": "..."}. type is meme, video or image.')
    try:
        j = sv.gemini_call(sv.VISION_MODELS, {'contents': [{'parts': [{'text': ask}]}],
                                              'generationConfig': {'responseMimeType': 'application/json'}})
        d = sv.gemini.extract_json(sv.gemini.response_text(j))
        found = [x for x in d.get('ideas') or [] if isinstance(x, dict) and x.get('search')]
        return found[:2], str(d.get('object') or '')
    except Exception as e:  # noqa
        sv.note('stand-in ideas', e)
        return [], ''


def model(query, line, audience):
    """A turning 3D object as a clip, or None."""
    try:
        found = stock_3d.search(query)
        for c in (sv.rank(line, query, found, audience) if found else [])[:2]:
            try:
                sv.download.n += 1
                out = stock_3d.render(c, sv.TMP / ('standin_%03d.mov' % sv.download.n))
                CREDITS.add((c['provider'] + ': ' + c['credit'] + ' ' + c['page']).strip())
                return out
            except Exception as e:  # noqa
                sv.note('3D model ' + c['provider'], e)
    except Exception as e:  # noqa
        sv.note('3D stand-in', e)
    return None


def stand_in(cfg, line, genre, audience, skip):
    """What to show when there is no literal footage: {'picks'}, {'model'} or {'text'}. None = the spoken words."""
    def attempt(x):
        if x.get('text'):
            return {'text': str(x['text'])}
        if str(x.get('type')).lower() == 'model':
            q = x.get('search') or ''
            made = model(str(q[0] if isinstance(q, list) else q), line, audience)
            return {'model': made} if made else None
        picks = footage(x, line, genre, audience, skip)
        return {'picks': picks} if picks else None

    own = cfg.get('fallback') or []
    for x in [own] if isinstance(own, (dict, str)) else own:
        got = attempt({'search': [x]} if isinstance(x, str) else x)
        if got:
            return got
    wanted = str(cfg.get('visual') or cfg.get('search') or line)
    more, thing = ideas(line, wanted)
    for x in more:
        kind = str(x.get('type') or 'meme').lower()
        got = attempt({'type': kind if kind in ('meme', 'video', 'image') else 'meme', 'search': x['search'],
                       'visual': x.get('visual') or str(x['search'])})
        if got:
            return got
    return attempt({'type': 'model', 'search': thing}) if thing else None


def tell(where, entry):
    used = ('other footage: ' + entry['picks'][0]['provider'] if entry.get('picks') else
            'a 3D object' if entry.get('model') else 'words on screen')
    sv.note('no literal footage', where + ', used ' + used)


def find_assets(scene, genre, audience, skip, want):
    """A search that breaks leaves this scene with the spoken words; the rest of the video is made as usual."""
    try:
        return search_assets(scene, genre, audience, skip, want)
    except Exception as e:  # noqa
        sv.note('scene %d search' % ((INDEX.get(id(scene)) or 0) + 1), e)
        PLAN.pop(INDEX.get(id(scene)), None)
        scene['layers'] = (scene.get('layers') or []) + scene.pop('_layers', [])
        PICKS[:], SEEN[:] = [], [skip]
        return []


def search_assets(scene, genre, audience, skip, want):
    n = INDEX.get(id(scene))
    line = scene['narration']
    CTX[:] = [genre, audience]
    picks = []
    if scene.get('cuts'):
        PLAN[n] = []
        for i, c in enumerate(scene['cuts']):
            used = skip | {p['url'] for p in picks}
            typ = str(c.get('type') or 'auto').lower()
            found = footage(c, line, genre, audience, used) if c.get('search') and typ != 'words' else []
            entry = {'picks': found}
            if not found:
                entry = (stand_in(c, line, genre, audience, used) if typ != 'words' else None) or {}
                if typ != 'words':
                    tell('scene %d cut %d' % ((n or 0) + 1, i + 1), entry)
            PLAN[n].append(entry)
            picks += (entry.get('picks') or [])[:1]
    else:
        draft = dict(scene)  # a failed search writes a words screen into what it is given
        before = len(sv.ERRORS)
        picks = _find(draft, genre, audience, skip, want)
        entry = None
        if not picks and str(scene.get('type') or 'auto').lower() not in ('words', 'color'):
            entry = stand_in(scene, line, genre, audience, skip)
        if entry:
            sv.ERRORS[before:] = [x for x in sv.ERRORS[before:] if not x.startswith('scene: nothing relevant')]
            tell('scene %d' % ((n or 0) + 1), entry)
            if entry.get('picks'):
                picks = entry['picks']
            else:
                PLAN[n] = [entry]
        elif 'layers' in draft:
            scene['layers'] = draft['layers']
    # the layers were set aside so that none is dropped; a words screen keeps its own underneath
    scene['layers'] = (scene.get('layers') or []) + scene.pop('_layers', [])
    for l in scene['layers']:
        if l.get('until'):
            words = scene_words(n)
            a = snd.find_word(words, l.get('on'))
            b = snd.find_word(words[a or 0:], l['until'])
            if b is None:
                sv.note('trigger word not found', l['until'])
            else:
                start = words[a][1] - scene_start(n) if a is not None else 0.2
                l['dur'] = max(0.3, words[(a or 0) + b][2] - scene_start(n) - start)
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


def clips_for(entry, spare, taken, need):
    """([(path, seconds, is still, focus, kind)], seconds left over). A short clip is followed by the next best one."""
    own = entry.get('picks') or []
    out, left = [], need
    for i, pick in enumerate(own + spare):
        if left <= 0.01:
            break
        if i and (pick['url'] in SEEN[0] or pick['url'] in taken):
            continue
        path = download(pick)
        if not path:
            continue
        _, _, dur, fmt = fx.probe(path)
        still = fx.is_still(fmt) or dur <= 0
        take = left if still or dur >= left - HOLD else max(MIN_SHOT, dur)
        if left - take < MIN_SHOT:
            take = left
        out.append((path, take, still, pick.get('focus') or (.5, .5), pick['kind']))
        left -= take
        SEEN[0].add(pick['url'])
        CREDITS.add((pick['provider'] + ': ' + pick['credit'] + ' ' + pick['page']).strip())
    return out, max(0.0, left)


def visuals(n, c, entry, spare, taken, need):
    """What fills one cut, in order: [(path, seconds, is still, focus, kind, stand-in without a clip)]."""
    if not entry.get('picks'):
        return [(None, need, False, None, '', entry)]
    clips, left = clips_for(entry, spare, taken, need)
    other = None
    if left > GAP or not clips:
        other = stand_in(c, SCENES[n]['narration'], CTX[0], CTX[1], set(SEEN[0])) or {}
        if other.get('picks'):
            more, left = clips_for(other, [], set(), left)
            clips += more
            other = None if left <= GAP else {}
    out = [x + (None,) for x in clips]
    if other is not None and left > 0.01:
        out.append((None, left, False, None, '', other))
    elif left > 0.01 and out:  # only a short stretch is left: the last clip stays on
        out[-1] = (out[-1][0], out[-1][1] + left) + out[-1][2:]
    return out


def words_clip(n, start, size, part, text=''):
    """The spoken words (or the package's `text`) popping up on the plain background."""
    plain, ass = Path(str(part) + '.bg.mp4'), Path(str(part) + '.ass')
    _shot(None, '', size, plain)
    need, base = size / fx.FPS, scene_start(n)
    said = [(w, t - base) for w, t, _ in scene_words(n)]
    mine = [x for x in said if start - 0.05 <= x[1] < start + need - 0.05] or said[-2:]
    groups = [mine[i:i + 2] for i in range(0, len(mine), 2)]
    if text or not groups:
        events = [(0.0, need, text)]
    else:
        begins = [0.0] + [max(0.0, g[0][1] - start) for g in groups[1:]]
        events = [(a, b, ' '.join(w for w, _ in g)) for g, a, b in zip(groups, begins, begins[1:] + [need])]
    rows = ['Dialogue: 0,%s,%s,big,{\\fscx40\\fscy40\\t(0,140,\\fscx100\\fscy100)}%s' % (
        sv.ts(a), sv.ts(b), t.replace('{', '').replace('}', '').replace('\n', '\\N')) for a, b, t in events]
    ass.write_text('[Script Info]\nPlayResX: %d\nPlayResY: %d\n\n[V4+ Styles]\n'
                   'Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,Bold,BorderStyle,Outline,Shadow,Alignment,'
                   'MarginL,MarginR,MarginV\nStyle: big,Noto Sans Devanagari,%d,&H00FFFFFF,&H00505050,1,1,6,6,5,60,60,0\n\n'
                   '[Events]\nFormat: Layer,Start,End,Style,Text\n' % (fx.W, fx.H, min(fx.W, fx.H) * 15 // 100) +
                   '\n'.join(rows) + '\n', encoding='utf-8')
    fx.ff('-i', plain, '-vf', 'ass=%s:fontsdir=/usr/share/fonts/truetype/noto' % ass, '-frames:v', size, *fx.ENC, part)


def model_clip(mov, size, part):
    plain = Path(str(part) + '.bg.mp4')
    _shot(None, '', size, plain)
    composite(plain, [{'path': mov, 'mode': 'pip', 't0': 0.0, 't1': size / fx.FPS, 'pos': 'center', 'anim': 'none',
                       'loop': True, 'size': 0.36 if fx.W > fx.H else 0.6}], part, size)


def late_effects(part, names, t, size):
    """Effects named on the whole scene, fired on its word inside whichever visual is showing then."""
    k = int(t * fx.FPS)
    chain = []
    if 'freeze' in names and 0 < k < size:
        chain.append('trim=end_frame=%d,tpad=stop_mode=clone:stop=%d' % (k + 1, size - k))
    chain += [fx.LOOKS[x].replace('{t}', str(round(t, 3))) for x in names if x in fx.LOOKS]
    if chain:
        done = Path(str(part) + '.fx.mp4')
        fx.ff('-i', part, '-vf', ','.join(chain), '-frames:v', size, *fx.ENC, done)
        done.replace(part)


def planned(n, frames, out, looks, hit, transition):
    """The scene as its `cuts` say: each one starts on its word and runs to the next."""
    total = frames / fx.FPS
    base, words = scene_start(n), scene_words(n)
    plan = SCENES[n].get('cuts') or [{}]
    late = [x for x in looks if x in HITS]
    looks = [x for x in looks if x not in HITS]

    def when(key, first=0):
        i = snd.find_word(words[first:], key) if key else None
        return (None, first) if i is None else (words[first + i][1] - base, first + i + 1)

    starts, after = [0.0], 0
    for i, c in enumerate(plan):
        t, after = when(c.get('on'), after)
        if not i:
            continue
        if t is None or not starts[-1] + 0.1 < t < total - 0.1:
            sv.note('cut', 'scene %d cut %d: word not usable, spaced evenly' % (n + 1, i + 1))
            t = starts[-1] + (total - starts[-1]) / (len(plan) - i + 1)
        starts.append(t)
    parts, held = [], 0.0
    taken = {e['picks'][0]['url'] for e in PLAN[n] if e.get('picks')}
    spare = [p for e in PLAN[n] for p in (e.get('picks') or [])[1:]]
    for j, (c, entry, a, b) in enumerate(zip(plan, PLAN[n], starts, starts[1:] + [total])):
        first = round(a * fx.FPS)
        size = round(b * fx.FPS) - first
        if size < 1:
            continue
        start = first / fx.FPS
        own_fx = list(c.get('fx') or [])
        mine = list(looks) + list(c.get('look') or []) + own_fx + (['tv'] if c.get('frame') == 'tv' else [])
        mine = list(dict.fromkeys(mine))
        word = when(c.get('hit'))[0]
        try:
            shows = visuals(n, c, entry, (entry.get('picks') or [])[1:] + spare, taken, size / fx.FPS)
        except Exception as e:  # noqa
            sv.note('cut scene %d' % (n + 1), e)
            shows = [(None, size / fx.FPS, False, None, '', {})]
        done = 0.0
        for k, (path, take, still, focus, kind, other) in enumerate(shows):
            begin = round((start + done) * fx.FPS)
            frames_here = (first + size if k >= len(shows) - 1 else round((start + done + take) * fx.FPS)) - begin
            done += take
            if frames_here < 1:
                continue
            at_start = begin / fx.FPS
            end = at_start + frames_here / fx.FPS
            part = Path(str(out) + '.%d_%d.mp4' % (j, k))
            try:
                if path:
                    use, need = path, frames_here / fx.FPS
                    dur = 0 if still else fx.probe(path)[2]
                    if not still and dur < need:
                        use = piece(path, 0, need, Path(str(part) + '.src.mp4'))
                        held += need - dur
                    struck = (k == 0) if word is None else (at_start <= max(word, a) < end)
                    how = (c.get('move') or 'static') if struck else 'static'
                    keep = mine if struck else [x for x in mine if x not in HITS]
                    at = max(0.2, word - at_start) if word is not None and struck else 0.2
                    _shot(use, kind, frames_here, part, how, on_canvas(use, focus), at, keep,
                          c.get('transition') or (transition if not j and not k else 'cut'))
                elif other.get('model'):
                    model_clip(other['model'], frames_here, part)
                else:
                    words_clip(n, at_start, frames_here, part, other.get('text', ''))
            except Exception as e:  # noqa
                sv.note('cut scene %d' % (n + 1), e)
                try:
                    words_clip(n, at_start, frames_here, part)
                except Exception:  # noqa
                    _shot(None, '', frames_here, part)
            if at_start <= hit < end:
                try:
                    late_effects(part, [x for x in late if x not in own_fx], hit - at_start, frames_here)
                except Exception as e:  # noqa
                    sv.note('scene effect %d' % (n + 1), e)
            parts.append(part)
    sv.concat(parts, out)
    polish.FOCUS[str(out)] = next((e['picks'][0].get('focus') for e in PLAN[n]
                                   if e.get('picks') and e['picks'][0].get('focus')), (.5, .5))
    CUTS.append('- scene %d: %.1f s, %d visuals for %d cuts%s' % (
        n + 1, total, len(parts), len(plan), ', %.1f s held on a last frame' % held if held > HOLD else ''))


def shot(src, kind, frames, out, move='slow_in', focus=(.5, .5), hit=0.3, looks=(), transition='cut'):
    name = Path(out).stem
    n = int(name[1:].split('_')[0]) if re.fullmatch(r's\d+_\d+', name) else None
    if n in PLAN:
        return planned(n, frames, out, list(looks), hit, transition)
    if src is None or n is None:
        return _shot(src, kind, frames, out, move, focus, hit, looks, transition)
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
        elif still and inside and move != 'static':
            at, how = inside[len(inside) // 2], 'punch_in'
        # a clip that has to come back is framed differently: in the TV, then tight
        if 'tv' in looks or (again == 1) or (still and again == 0 and n % 2):
            keep.append('tv')
        elif again > 1 and move != 'static':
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
        if l['mode'] in ('pip', 'key') and not l.get('loop') and not fx.is_still(fmt) and dur > 0:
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
    """A pause exists only for a sound that plays in it, and is as long as that sound. The closing one is never clipped."""
    for n, gap in enumerate(snd.PAUSES):
        paths = [p for p, r in snd.META.items() if r.get('scene') == n and r.get('at') == 'pause']
        if not gap or not paths:
            snd.PAUSES[n] = 0.0
            continue
        try:
            fill = max(len(heard_part(polish.samples(p, 10))) / RATE for p in paths) + 0.15  # room for the fade
        except Exception:  # noqa
            fill = gap
        closing = n == len(snd.PAUSES) - 1
        snd.PAUSES[n] = min(fill, snd.MEME_SECONDS) if closing else min(gap, fill, 2.5)
    snd.tts(text, style, out)


# ------------------------------------------------------------------ effects: landed on the word
def lead_in(a):
    """Seconds before the sound reaches half its peak, at most 0.35."""
    w = polish.windows(a, RATE // 100)
    return min(0.35, float(np.argmax(w >= w.max() * 0.5)) / 100) if w.max() > 0 else 0.0


def landing(req):
    """Where a sound sits on its word: short accents on it, a riser up to it, every other sound as the word ends."""
    if req.get('land') in ('start', 'end', 'before'):
        return req['land']
    name = str(req.get('name'))
    return 'before' if name == 'riser' else 'start' if name in ACCENTS else 'end'


def ducking(speech, level):
    """Gain for a sound at each moment: full in silence, lower while the voice is speaking."""
    size = RATE // 50
    talking = (polish.windows(speech, size) > level * 0.12).astype(np.float64)
    talking = np.convolve(talking, np.ones(5) / 5, 'same')
    return np.repeat(1.0 - (1.0 - DUCK) * talking, size).astype(np.float32)


def mix_effects(voice, items, out):
    if not items:
        return voice
    speech = polish.samples(voice)
    level = polish.voice_level(speech)
    mix = np.pad(speech, (0, RATE))
    duck = ducking(speech, level)
    duck = np.pad(duck, (0, max(0, len(mix) - len(duck))), constant_values=1.0)
    for path, at, vol in items:
        try:
            req = snd.META.get(str(path)) or {}
            words = scene_words(req['scene']) if 'scene' in req else []
            found = snd.find_word(words, req['on']) if words and req.get('on') else None
            how = landing(req)
            if words and req.get('at') == 'pause':
                how, at = 'pause', snd.PAUSE_AT.get(req['scene'], words[-1][2] + 0.05)
            elif found is not None:
                at = words[found][2] - 0.05 if how == 'end' else words[found][1]
            elif words:  # no usable trigger word: as the line ends
                how, at = 'end', max(words[0][1], words[-1][2] - 0.15)
            end = next((b for b in polish.BOUNDS if b > at + 0.05), at + polish.MAX_SOUND)
            longest, asked = polish.MAX_SOUND, float(req.get('dur') or 0)
            try:
                polish.MAX_SOUND = asked or longest
                a = polish.prepare(polish.samples(path, 12), level, asked or max(1.6, end - at + 0.8),
                                   min(1.5, max(0.3, vol / 0.4)))
            finally:
                polish.MAX_SOUND = longest
            if how == 'pause':
                shift = 0.0
            elif how == 'before':
                shift = len(a) / RATE
            else:
                shift = lead_in(a) if how == 'start' else min(lead_in(a), 0.05)
            i = max(0, int((at - shift) * RATE))
            size = max(0, min(len(a), len(mix) - i))
            mix[i:i + size] += a[:size] if how == 'start' else a[:size] * duck[i:i + size]
        except Exception as e:  # noqa
            sv.note('sound', e)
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


_plan = snd.plan


def narrated(pkg):
    return [s for s in pkg['scenes'] if str(s.get('narration', '')).strip()]


def plan(pkg):
    """`ambience` may also be a list: several background sounds at different moments of one scene."""
    scenes = narrated(pkg)
    many = {n: s.pop('ambience') for n, s in enumerate(scenes) if isinstance(s.get('ambience'), list)}
    reqs, counts = _plan(pkg)
    for n, items in many.items():
        for x in items:
            req = snd.request(x, 'bed', n, scenes[n]['narration'], len(reqs))
            if req:
                req['span'] = max(1, min(int(req.get('scenes') or 1), snd.BED_SCENES))
                reqs.append(req)
                snd.BEDS.append(req)
    return reqs, counts


# ------------------------------------------------------------------ score every sound, not only the first batch
_score = snd.score


def score(reqs):
    """One listening call takes MAX_CLIPS clips, so a package with many sounds is scored in several."""
    marks, start = {}, 0
    while start < len(reqs):
        end, count = start, 0
        while end < len(reqs) and count + len(reqs[end]['clips']) <= snd.MAX_CLIPS:
            count += len(reqs[end]['clips'])
            end += 1
        end = max(end, start + 1)
        marks.update({(r + start, k): v for (r, k), v in _score(reqs[start:end]).items()})
        start = end
    return marks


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
    SCENES[:] = narrated(pkg)
    for n, s in enumerate(SCENES):
        INDEX[id(s)] = n
        for x in [s] + list(s.get('cuts') or []):
            if str(x.get('move')).lower() == 'none':
                x['move'] = 'static'
        for i, l in enumerate(s.get('layers') or []):
            if isinstance(l.get('pos'), list):  # an exact spot, as [x, y] from 0 to 1
                name = 'at%d_%d' % (n, i)
                fx.POS[name] = tuple(l['pos'][:2])
                l['pos'] = name
            elif not l.get('pos') and l.get('kind') not in ('text', 'arrow', 'circle', 'title'):
                l['pos'] = 'auto'
        s['_layers'] = s.pop('layers', None) or []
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
sv.tts, sv.gemini.extract_json, sv.make, snd.plan, snd.score = tts, extract_json, make, plan, score

if __name__ == '__main__':
    sv.main()
