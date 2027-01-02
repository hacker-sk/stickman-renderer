"""On top of stock_fixes.py: every silence and sound timing can be set by the package. Anything left out keeps the
preset value. Fields are described in jobs/stock_timing.md.
Run: python pipeline/stock_timing.py jobs/stock.json"""
import re
import sys
import time
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_fixes  # noqa: E402  (installs the earlier layers)

stock_log, sync = stock_fixes.stock_log, stock_fixes.sync
snd, sv, fx, polish = sync.snd, sync.sv, sync.fx, sync.polish
RATE = snd.RATE

OWN = {'max_gap': 0.45, 'keep_gap': 0.3, 'tail': 0.6, 'bed_lead': 0.15, 'bed_tail': 0.35, 'fade_in': None,
       'fade_out': 0.5}
SHARED = {  # package name -> where its preset lives
    'duck': (sync, 'DUCK'), 'sound_db': (polish, 'UNDER_VOICE_DB'), 'sound_seconds': (polish, 'MAX_SOUND'),
    'meme_seconds': (snd, 'MEME_SECONDS'), 'bed_db': (snd, 'BED_UNDER_DB'), 'phrase_bed_db': (snd, 'HIT_UNDER_DB'),
    'bed_seconds': (snd, 'BED_SECONDS'), 'shot_max': (sync, 'MAX_SHOT'), 'shot_min': (sync, 'MIN_SHOT'),
    'still_max': (sync, 'MAX_STILL')}
SET = dict(OWN)
SCENE_PAUSES = {}  # narrated scene number -> [(after key, seconds or 'auto')]
PLACED = {}  # (scene, after key) -> (start, seconds) of a pause in the finished voice


def after_key(after):
    """'end' = after the line, 'start' = before its first word, else the word the pause follows."""
    if after is None:
        return 'end'
    word = re.sub(r'[^\w\u0900-\u097f]', '', str(after))
    return 'start' if word in ('', 'start') else word


def number(value, preset, name):
    if value is None:
        return preset
    try:
        return float(value)
    except (TypeError, ValueError):
        sv.note('timing', '%s is not a number, preset used' % name)
        return preset


def read(pkg):
    """Take the timing fields out of the package. The pause fields are removed so the older layers do not see them."""
    given = pkg.get('timing') or {}
    for name in given:
        if name not in OWN and name not in SHARED:
            sv.note('timing', 'unknown setting ' + str(name))
    for name, preset in OWN.items():
        SET[name] = number(given.get(name), preset, name)
    for name, (where, attr) in SHARED.items():
        if name in given:
            setattr(where, attr, number(given[name], getattr(where, attr), name))
    SCENE_PAUSES.clear()
    for n, s in enumerate(sync.narrated(pkg)):
        before, middle, end = s.pop('pause_before', None), s.pop('pauses', None), s.pop('pause_after', None)
        wanted = [] if before is None else [('start', before)]
        for p in middle or []:
            if isinstance(p, dict) and p.get('after') is not None:
                wanted.append((after_key(p['after']), p.get('seconds', 'auto')))
            else:
                sv.note('pause left out', 'scene %d: a pause needs "after"' % (n + 1))
        if end is not None:
            wanted.append(('end', end))
        if wanted:
            SCENE_PAUSES[n] = wanted


# ------------------------------------------------------------------ pauses in the voice
def sound_length(n, key):
    """Audible length of the longest sound that plays in this pause ("auto")."""
    paths = [p for p, r in snd.META.items()
             if r.get('scene') == n and r.get('at') == 'pause' and after_key(r.get('after')) == key]
    if not paths:
        return 0.0
    try:
        longest = max(len(sync.heard_part(polish.samples(p, 10))) / RATE for p in paths)
        return min(snd.MEME_SECONDS, longest + 0.15)
    except Exception as e:  # noqa
        sv.note('pause length', e)
        return 0.0


def pause_points(words):
    """{number of words spoken before the pause: [(scene, after key, seconds)]}"""
    points = {}
    for n, wanted in sorted(SCENE_PAUSES.items()):
        if n >= len(snd.COUNTS):
            continue
        first, count = sum(snd.COUNTS[:n]), snd.COUNTS[n]
        mine = [(w, 0, 0) for w in words[first:first + count]]
        for key, value in wanted:
            if key in ('start', 'end'):
                at = first if key == 'start' else first + count
            else:
                i = snd.find_word(mine, key)
                if i is None:
                    sv.note('pause left out', 'scene %d: word not found: %s' % (n + 1, key))
                    continue
                at = first + i + 1
            auto = str(value).lower() == 'auto'
            seconds = sound_length(n, key) if auto else max(0.0, number(value, 0.0, 'pause'))
            if seconds:
                points.setdefault(at, []).append((n, key, seconds))
    return points


def quietest(data, params, last, following):
    """The quietest spot between two words that run together."""
    rate = params.framerate
    a = np.frombuffer(data, dtype='<i2').reshape(-1, params.nchannels).astype(np.float64).mean(axis=1)
    middle, size = (last[2] + following[1]) / 2, rate // 100
    low, high = max(0, int((middle - 0.12) * rate)), min(len(a) - size, int((middle + 0.12) * rate))
    best = min(range(low, max(low + 1, high), size), key=lambda i: float(np.abs(a[i:i + size]).sum()))
    return (best + size // 2) / rate


def insert(voice, timed, points):
    """Put the silences into the voice file and return the word timings moved to match."""
    with wave.open(str(voice), 'rb') as w:
        params = w.getparams()
        data = w.readframes(w.getnframes())
    width, rate = params.sampwidth * params.nchannels, params.framerate
    total = len(data) // width / rate
    runs = snd.quiet_runs(data, params)
    out, done, shift, moved, word, onset = [], 0, 0.0, [], 0, None

    def carry(upto):
        here = [(w, a + shift, b + shift) for w, a, b in timed[word:upto]]
        if onset is not None and here:  # speech returns where the voice really comes back
            here[0] = (here[0][0], onset, max(here[0][2], onset + 0.1))
        return here

    for key in sorted(points):
        at = min(key, len(timed))
        here = carry(at)
        if here:
            moved, onset = moved + here, None
        word = at
        if at == 0:
            head = runs[0][1] if runs and runs[0][0] <= 0.05 else 0.0
            cut, back, resume = 0.0, max(0.0, head - 0.05), head
        elif at >= len(timed):
            run = snd.gap_after(runs, timed[-1], None, total)
            cut, back, resume = min(run[0] + 0.03, total), total, total
        else:
            run = snd.gap_after(runs, timed[at - 1], timed[at], total)
            if run:
                cut = min(run[0] + 0.03, total)
                back, resume = max(cut, run[1] - 0.05), run[1]
            else:
                cut = back = resume = quietest(data, params, timed[at - 1], timed[at])
                sv.note('pause inside running speech, listen before using', 'after "%s"' % timed[at - 1][0])
        cut = max(cut, done / rate)
        back = max(back, cut)
        gap = sum(p[2] for p in points[key])
        out += [data[done * width:int(cut * rate) * width], b'\0' * (int(gap * rate) * width)]
        start = cut + shift
        for n, after, seconds in points[key]:
            PLACED[(n, after)] = (start, seconds)
            snd.PAUSE_AT[n if after == 'end' else (n, after)] = start
            start += seconds
        if moved:
            text, a, b = moved[-1]
            moved[-1] = (text, min(a, cut + shift), min(b, cut + shift))
        shift += gap - (back - cut)
        done = int(back * rate)
        if at < len(timed):
            onset = resume + shift
    moved += carry(len(timed))
    out.append(data[done * width:])
    with wave.open(str(voice), 'wb') as w:
        w.setparams(params)
        w.writeframes(b''.join(out))
    return moved


def add_silence(voice, seconds):
    with wave.open(str(voice), 'rb') as w:
        params = w.getparams()
        data = w.readframes(w.getnframes())
    with wave.open(str(voice), 'wb') as w:
        w.setparams(params)
        w.writeframes(data + b'\0' * (int(seconds * params.framerate) * params.sampwidth * params.nchannels))


def tts(text, style, out):
    snd.PAUSE_AT.clear()
    PLACED.clear()
    snd.TIMES[:] = []
    snd._tts(text, style, out)
    try:
        words = text.split()
        points = pause_points(words)
        if points:
            lang = 'hi' if re.search('[\u0900-\u097f]', text) else 'en'
            snd.TIMES[:] = insert(out, snd._word_times(words, fx.probe(out)[2], out, lang), points)
    except Exception as e:  # noqa
        PLACED.clear()
        snd.PAUSE_AT.clear()
        sv.note('pauses left out', e)
    if SET['tail'] > 0.6:
        add_silence(out, SET['tail'] - 0.6)
    stock_log.MARK[0] = time.time()


_quiet_cut = sync.quiet_cut


def quiet_cut(a, rate):
    """Natural gaps in the voice longer than max_gap are shortened to keep_gap."""
    longest = max(0.0, SET['max_gap'])
    return _quiet_cut(a, rate, longest, min(max(0.0, SET['keep_gap']), longest))


# ------------------------------------------------------------------ background sounds
def window(bed):
    """(start, end) of a background sound. `pause`: stop (preset), through, or only."""
    first = bed['scene']
    mode = str(bed.get('pause') or 'stop').lower()
    if mode == 'only':
        spot = PLACED.get((first, after_key(bed.get('after'))))
        if not spot:
            sv.note('background sound', 'scene %d: no pause to play in' % (first + 1))
            return 0.0, 0.0
        return spot[0], spot[0] + spot[1]

    def said(scenes):
        return [w for n in range(first, min(first + scenes, len(snd.COUNTS))) for w in sync.scene_words(n)]

    words, reach = said(bed['span']), said(int(snd.BED_SCENES))
    if not words:
        return 0.0, 0.0
    lead = max(0.0, number(bed.get('lead'), SET['bed_lead'], 'lead'))
    trail = max(0.0, number(bed.get('tail'), SET['bed_tail'], 'tail'))
    at = 0
    if bed.get('on'):
        found = snd.find_word(words, bed['on'])
        if found is None:
            sv.note('trigger word not found', bed['on'])
        else:
            at = found
    start = max(0.0, words[at][1] - lead)
    end = words[-1][2] + trail
    if bed.get('until'):
        found = snd.find_word(reach[at:], bed['until'])
        if found is None:
            sv.note('trigger word not found', bed['until'])
        else:
            end = reach[at + found][2] + trail
    elif bed.get('dur'):
        end = min(reach[-1][2] + trail, start + float(bed['dur']))
    if mode == 'through':
        for begin, seconds in sorted(PLACED.values()):
            if start <= begin <= end + 0.1:
                end = max(end, begin + seconds)
    else:
        end = min([end] + [begin for begin, _ in PLACED.values() if begin > start + 0.5])
    return start, min(end, start + snd.BED_SECONDS)


# ------------------------------------------------------------------ mixing
def put(mix, a, at):
    i = max(0, int(at * RATE))
    size = max(0, min(len(a), len(mix) - i))
    mix[i:i + size] += a[:size]


def mix_sounds(voice, items, out):
    """Sounds in a pause are placed here; sounds along the narration go through the earlier layers."""
    along, silent = [], []
    for path, at, vol in items:
        req = snd.META.get(str(path)) or {}
        spot = PLACED.get((req.get('scene'), after_key(req.get('after')))) if req.get('at') == 'pause' else None
        if spot:
            silent.append((path, vol, req, spot))
            continue
        if req.get('at') == 'pause' and req.get('scene') in snd.PAUSE_AT:
            req.pop('at')  # it names a pause that does not exist
        along.append((path, at, vol))
    result, normal = voice, polish.MAX_SOUND
    try:
        for longer in (False, True):
            group = [x for x in along if ((snd.META.get(str(x[0])) or {}).get('role') == 'meme') == longer]
            if group:
                polish.MAX_SOUND = snd.MEME_SECONDS if longer else normal
                result = snd._mix(result, group, Path(str(out) + ('.meme.wav' if longer else '.fx.wav')))
    except Exception as e:  # noqa
        sv.note('sound', e)
    finally:
        polish.MAX_SOUND = normal
    beds = [b for b in snd.BEDS if snd.PICKED.get(b['id'], (None,))[0]]
    if not silent and not beds:
        return result
    try:
        mix = np.pad(polish.samples(result), (0, RATE))
        level = polish.voice_level(polish.samples(voice))
    except Exception as e:  # noqa
        sv.note('sounds in pauses and background', e)
        return result
    for path, vol, req, (start, seconds) in silent:
        try:
            offset = max(0.0, number(req.get('offset'), 0.0, 'offset'))
            length = number(req.get('dur'), seconds - offset, 'dur')
            if length <= 0:
                continue
            polish.MAX_SOUND = length
            a = polish.prepare(polish.samples(path, 12), level, length, min(1.5, max(0.3, vol / 0.4)))
            put(mix, a, start + offset)
        except Exception as e:  # noqa
            sv.note('sound in pause', e)
        finally:
            polish.MAX_SOUND = normal
    for b in beds:
        try:
            begin, stop = window(b)
            i, j = int(begin * RATE), min(len(mix), int(stop * RATE))
            clip = polish.samples(snd.PICKED[b['id']][0], 40)
            heard = np.nonzero(np.abs(clip) > 0.02)[0]
            clip = clip[heard[0]:] if len(heard) else clip[:0]
            shortest = RATE // 10 if b.get('pause') == 'only' else RATE // 2
            if j - i < shortest or len(clip) < RATE // 10:
                continue
            bed = snd.loop(clip, j - i)
            want = min(2.5, max(0.3, float(b.get('volume') or 0.4) / 0.4))
            under = snd.HIT_UNDER_DB if b.get('on') else snd.BED_UNDER_DB
            bed = bed * min(level * 10 ** (under / 20) / max(polish.voice_level(bed), 1e-6) * want, 12.0)
            preset = SET['fade_in'] if SET['fade_in'] is not None else (0.05 if b.get('on') else 0.5)
            rise = min(len(bed) // 4, int(max(0.0, number(b.get('fade_in'), preset, 'fade_in')) * RATE))
            fall = min(len(bed) // 3, int(max(0.0, number(b.get('fade_out'), SET['fade_out'], 'fade_out')) * RATE))
            bed[:rise] *= np.linspace(0, 1, rise, dtype=np.float32)
            bed[len(bed) - fall:] *= np.linspace(1, 0, fall, dtype=np.float32)
            mix[i:j] += bed
        except Exception as e:  # noqa
            sv.note('background sound', e)
    try:
        with wave.open(str(out), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
        return out
    except Exception as e:  # noqa
        sv.note('sound mix', e)
        return result


# ------------------------------------------------------------------ hooks
_make = sv.make


def make(pkg, report):
    try:
        read(pkg)
    except Exception as e:  # noqa
        sv.note('timing settings', e)
    _make(pkg, report)
    if SET['tail'] < 0.6:
        try:
            video, short = sv.OUT / 'video.mp4', sv.OUT / 'video_tail.mp4'
            length = fx.probe(sv.TMP / 'voice.wav')[2] + max(0.0, SET['tail'])
            fx.ff('-i', video, '-t', round(length, 3), '-c', 'copy', short)
            short.replace(video)
        except Exception as e:  # noqa
            sv.note('short tail', e)
    if PLACED:
        report += ['', 'Pauses:'] + ['- scene %d (%s): %.2f s at %.1f s' % (n + 1, after, seconds, start)
                                     for (n, after), (start, seconds) in sorted(PLACED.items(), key=lambda p: p[1])]


sync.quiet_cut = quiet_cut
snd.window, fx.mix_sounds = window, mix_sounds
sv.tts, sv.make = tts, make

if __name__ == '__main__':
    sv.main()
