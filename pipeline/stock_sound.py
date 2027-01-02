"""Sounds for Stock Video, on top of stock_polish.py: effects and meme sounds ranked across sources, short background
sounds under a few scenes (never one track for the whole video), and optional pauses for a sound to land in.
One Gemini call listens to all shortlisted clips. If it cannot score, the video still renders with the best filtered clip.
Run: python pipeline/stock_sound.py jobs/stock.json"""
import base64
import math
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path
from urllib.parse import unquote

import numpy as np
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_polish as polish  # noqa: E402  (installs the house style and finishing rules)

sv = polish.sv
fx, lib, web = sv.fx, sv.lib, sv.web
RATE = polish.RATE
MIN_SCORE = 6
BED_UNDER_DB = -18    # a mood sound under whole scenes, against the usual level of the voice
HIT_UNDER_DB = -12    # one tied to a phrase, so the moment is felt
BED_SCENES = 10       # a background sound may run across this many scenes ...
BED_SECONDS = 20      # ... but never longer than this
MEME_SECONDS = 4.5
MAX_CLIPS = 36        # clips sent in the one scoring call

DETAILS = {}          # sound url -> words shown around it on its web page
PICKED = {}           # request id -> (path, candidate)
META = {}             # chosen file -> its request
BEDS = []             # requests for background sounds
PAUSES = []           # seconds of silence after each scene
PAUSE_AT = {}         # scene number -> second at which its silence starts
TIMES = []            # word timings after the pauses were added
HEARD = []            # the word timings the video was built with
ROWS = []             # lines for the report

PAGE_TEXT = """(ext) => {
  const re = new RegExp('\\\\.(' + ext + ')(\\\\?|$)', 'i'), out = {};
  for (const el of document.querySelectorAll('*')) {
    for (const a of el.attributes) {
      if (!re.test(a.value)) continue;
      let n = el, text = '';
      for (let i = 0; i < 6 && n && n !== document.body; i++, n = n.parentElement) {
        const t = (n.innerText || '').replace(/\\s+/g, ' ').trim();
        if (t.length > 300) break;
        if (t.length > text.length) text = t;
      }
      const label = el.getAttribute('title') || el.getAttribute('aria-label') || '';
      const url = new URL(a.value, location.href).href, words = (label + ' ' + text).trim();
      if (words.length > (out[url] || '').length) out[url] = words;
    }
  }
  return [out, document.title];
}"""

_visit = web.visit


def visit(url, ext):
    """The usual visit, plus the text the page shows next to each sound."""
    media, links = _visit(url, ext)
    if 'mp3' in ext:
        try:
            found, title = web.page().evaluate(PAGE_TEXT, ext)
            for u in media:
                DETAILS[u] = found.get(u) or DETAILS.get(u) or title
        except Exception:  # noqa
            pass
    return media, links


# ------------------------------------------------------------------ search, with whatever details a source gives
def item(provider, url, title='', extra='', seconds=0, downloads=0, rating=0, credit=''):
    c = lib.cand(provider, 'audio', url, '', credit or provider)
    c.update(title=str(title or ''), extra=str(extra or ''), seconds=float(seconds or 0), downloads=downloads or 0,
             rating=rating or 0)
    return c


def freesound(q, bed):
    if not lib.env('FREESOUND_API_KEY'):
        return []
    d = lib.get('https://freesound.org/apiv2/search/text/', {
        'query': q, 'page_size': 6, 'filter': 'duration:[%s]' % ('3 TO 90' if bed else '0 TO 8'),
        'fields': 'username,previews,name,tags,description,duration,avg_rating,num_ratings,num_downloads'},
        {'Authorization': 'Token ' + lib.env('FREESOUND_API_KEY')})
    return [item('freesound', h['previews']['preview-hq-mp3'], h.get('name'),
                 ' '.join(h.get('tags') or []) + ' ' + str(h.get('description') or '')[:200], h.get('duration'),
                 h.get('num_downloads'), h.get('avg_rating') if (h.get('num_ratings') or 0) >= 3 else 0,
                 h.get('username')) for h in d.get('results', [])]


def openverse(q, bed):
    d = lib.get('https://api.openverse.org/v1/audio/', {'q': q, 'page_size': 10})
    out = []
    for a in d.get('results', []):
        secs = (a.get('duration') or 0) / 1000
        if secs and (secs > 240 if bed else secs > 8):
            continue
        tags = ' '.join(str(t.get('name', '')) for t in a.get('tags') or [])
        out.append(item('openverse', a['url'], a.get('title'), tags, secs, credit=a.get('creator')))
    return out[:6]


def myinstants(q, bed):
    r = requests.get('https://www.myinstants.com/en/search/', params={'name': q}, headers=lib.UA, timeout=30)
    r.raise_for_status()
    out = []
    for m in list(re.finditer(r"play\('(/media/sounds/[^']+)'", r.text))[:6]:
        named = re.search(r'title="Play (.*?) sound"', r.text[m.end():m.end() + 300])
        name = named.group(1) if named else unquote(Path(m.group(1)).stem)
        out.append(item('myinstants', 'https://www.myinstants.com' + m.group(1), name))
    return out


def websites(q, bed):
    out = []
    for found in web.several('audio', q, want=4, tries=2):
        for c in found:
            stem = unquote(Path(c['url'].split('?')[0]).stem)
            out.append(item(c['provider'], c['url'], DETAILS.get(c['url']) or stem, stem))
    return out


def words_of(text):
    return {w for w in re.findall(r'\w+', str(text).lower().replace('_', ' ')) if len(w) > 2}


def fit(c, query, bed):
    """The free filter: how well the shown details match. A missing detail neither helps nor hurts."""
    want = words_of(query)
    n = max(1, len(want))
    score = 3 * len(want & words_of(c['title'])) / n + len(want & words_of(c['extra'])) / n
    score += min(1.0, math.log10(c['downloads'] + 1) / 5) + c['rating'] / 10
    if c['seconds'] and not bed and c['seconds'] > 6:
        score -= 1
    if c['seconds'] and bed and c['seconds'] < 4:
        score -= 0.5
    return score


def usable(path):
    a = polish.samples(path, 20)
    if len(a) < RATE // 12 or float(np.abs(a).max()) < 0.02:
        return False  # empty or silent
    return float((np.abs(a) > 0.999).mean()) < 0.02  # badly distorted


def shortlist(req, used):
    """Up to 3 downloaded clips, best match first, from different sources where possible."""
    bed = req['role'] == 'bed'
    sources = [myinstants, freesound, openverse, websites]
    pool = {}
    for q in req['queries'][:3]:
        for source in sources:
            try:
                for c in source(q, bed):
                    if c['url'] not in used:
                        c['fit'] = fit(c, q, bed)
                        pool.setdefault(c['url'], c)
            except Exception as e:  # noqa
                sv.note('sound ' + source.__name__, e)
        if len(pool) >= 6:
            break
    ranked = sorted(pool.values(), key=lambda c: -c['fit'])
    firsts = {}
    for c in ranked:
        firsts.setdefault(c['provider'], c)
    ordered = list(firsts.values())
    ordered.sort(key=lambda c: -c['fit'])
    ordered += [c for c in ranked if c not in ordered]
    out = []
    for c in ordered[:8]:
        path = sv.download(c, 20)
        try:
            if path and usable(path):
                out.append((path, c))
        except Exception as e:  # noqa
            sv.note('sound check', e)
        if len(out) == 3:
            break
    out.sort(key=lambda p: -p[1]['fit'])
    return out


# ------------------------------------------------------------------ one listening call for everything
def small_wav(path):
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-t', '6', '-i', str(path), '-ac', '1', '-ar', '16000', '-f', 'wav', '-'],
                       capture_output=True, check=True, timeout=120)
    return base64.b64encode(p.stdout).decode()


def score(reqs):
    """{(request number, clip number): score}. Empty when Gemini cannot answer; that never stops the video."""
    try:
        parts, sent = [], 0
        for r, req in enumerate(reqs):
            if sent + len(req['clips']) > MAX_CLIPS:
                break
            parts.append({'text': 'Request %d. Use: %s. Spoken line: %s. Wanted sound: %s' % (
                r, req['role'], req['line'], req['want'])})
            for k, (path, _) in enumerate(req['clips']):
                parts += [{'text': 'Request %d, clip %d:' % (r, k)},
                          {'inlineData': {'mimeType': 'audio/wav', 'data': small_wav(path)}}]
                sent += 1
        if not sent:
            return {}
        ask = ('Listen to every clip. Score each 0-10 for how well it does the wanted job in a short narrated video. '
               'effect: short, clear, on one moment. meme: the recognisable meme sound asked for. bed: a background mood '
               'that can sit quietly under a voice (no talking). 0-5: wrong sound, wrong mood, noisy or unclear. '
               'Reply as JSON {"scores": [{"r": 0, "c": 0, "score": 7}]}')
        j = sv.gemini_call(sv.VISION_MODELS, {'contents': [{'parts': [{'text': ask}] + parts}],
                                              'generationConfig': {'responseMimeType': 'application/json'}})
        rows = sv.gemini.extract_json(sv.gemini.response_text(j))['scores']
        return {(int(b['r']), int(b['c'])): float(b['score']) for b in rows}
    except Exception as e:  # noqa
        sv.note('sound scoring (best filtered clips used instead)', e)
        return {}


def built_in(name):
    if name not in fx.SOUNDS:
        return None
    out = sv.TMP / ('made_%s.wav' % name)
    fx.sound(name, out)
    return out


def choose(reqs):
    used = set()
    for req in reqs:
        try:
            req['clips'] = shortlist(req, used)
            used.update(c['url'] for _, c in req['clips'])
            made = built_in(req['name'])
            if made:
                req['clips'].append((made, None))
        except Exception as e:  # noqa
            sv.note('sound search', e)
            req['clips'] = []
    scores = score(reqs)
    taken = set()
    for r, req in enumerate(reqs):
        clips = req['clips']
        marked = [(scores[(r, k)], k) for k in range(len(clips)) if (r, k) in scores]
        pick, how = None, 'nothing suitable, left silent'
        if marked:
            good = [(s, k) for s, k in sorted(marked, key=lambda m: -m[0]) if s >= MIN_SCORE]
            fresh = [(s, k) for s, k in good if clips[k][1] is None or clips[k][1]['url'] not in taken]
            if good:
                s, k = (fresh or good)[0]
                pick, how = clips[k], 'score %.0f/10' % s
            else:
                made = [c for c in clips if c[1] is None]
                pick, how = (made[0], 'built-in, others scored low') if made else (None, how)
        elif clips:
            made = [c for c in clips if c[1] is None]
            pick, how = (made or clips)[0], 'not scored, free filter'
        path, cand = pick or (None, None)
        if path:
            out = sv.TMP / ('pick_%02d%s' % (r, Path(path).suffix))
            shutil.copy(path, out)
            path = out
            if cand:
                taken.add(cand['url'])
            META[str(path)] = req
        PICKED[req['id']] = (path, cand)
        source = (cand['provider'] + ': ' + cand['title'][:50].replace('|', ' ')) if cand else ('built-in' if path else '-')
        ROWS.append('| %d | %s | %s | %s | %s |' % (req['scene'] + 1, req['role'], req['name'], source, how))
        sv.log('sound', ROWS[-1])


# ------------------------------------------------------------------ read the package
def request(x, role, scene, line, number):
    x = {'name': x} if isinstance(x, str) else dict(x)
    queries = x.get('search') or x.get('name') or []
    queries = [queries] if isinstance(queries, str) else list(queries)
    if not queries:
        return None
    name = str(x.get('name') or queries[0])
    if x.get('kind') == 'meme' and role != 'bed':
        role = 'meme'
    return dict(x, id='__sound%d' % number, name=name, role=role, scene=scene, line=line, queries=queries,
                want=str(x.get('want') or name))


def plan(pkg):
    scenes = [s for s in pkg['scenes'] if str(s.get('narration', '')).strip()]
    reqs = []
    for n, s in enumerate(scenes):
        PAUSES.append(min(3.0, max(0.0, float(s.get('pause_after') or 0))))
        wanted = s.get('sfx') or []
        wanted = [wanted] if isinstance(wanted, (str, dict)) else wanted
        kept = []
        for x in wanted:
            req = request(x, 'effect', n, s['narration'], len(reqs))
            if req:
                reqs.append(req)
                kept.append({'name': req['id'], 'on': req.get('on'), 'volume': req.get('volume')})
        s['sfx'] = kept
        if s.get('ambience'):
            req = request(s['ambience'], 'bed', n, s['narration'], len(reqs))
            if req:
                span = min(int(req.get('scenes') or 1), BED_SCENES, max(1, len(scenes) - 1))
                req['span'] = max(1, span)
                reqs.append(req)
                BEDS.append(req)
    return reqs, [len(s['narration'].split()) for s in scenes]


def find_sound(name):
    return PICKED.get(name, (None, None))


# ------------------------------------------------------------------ pauses in the voice
COUNTS = []
_tts, _word_times = sv.tts, sv.word_times


def quiet_runs(data, params, shortest=0.12):
    """[(start, end)] in seconds of every stretch of the voice file with no voice in it."""
    a = np.frombuffer(data, dtype='<i2').reshape(-1, params.nchannels).astype(np.float64).mean(axis=1)
    size = params.framerate // 100
    n = len(a) // size
    if not n:
        return []
    level = np.sqrt((a[:n * size].reshape(n, size) ** 2).mean(axis=1))
    silent = np.concatenate([[False], level < max(level.max() * 0.02, 1.0), [False]])
    edges = np.flatnonzero(silent[1:] != silent[:-1])
    return [(i * size / params.framerate, j * size / params.framerate) for i, j in zip(edges[::2], edges[1::2])
            if (j - i) / 100 >= shortest]


def gap_after(runs, last, following, total):
    """The silence that really ends a line, near where the word timing puts it. None = the words run together."""
    if following is None:
        tail = [r for r in runs if r[1] >= total - 0.05]
        return tail[-1] if tail else (total, total)
    middle = (last[2] + following[1]) / 2
    low = (last[1] + last[2]) / 2
    high = max((following[1] + following[2]) / 2, following[1] + 0.3)
    near = [r for r in runs if r[1] > low and r[0] < high]
    return max(near, key=lambda r: r[1] - r[0] - 0.3 * abs(sum(r) / 2 - middle)) if near else None


def add_pauses(voice, timed):
    """Put each pause inside a silence that is really there, never at an estimated spot inside a word. The sound starts
    right after the last word and speech returns right after the sound. Later words move to match."""
    with wave.open(str(voice), 'rb') as w:
        params = w.getparams()
        data = w.readframes(w.getnframes())
    width, rate = params.sampwidth * params.nchannels, params.framerate
    total = len(data) // width / rate
    runs = quiet_runs(data, params)
    out, done, shift, moved, first, onset = [], 0, 0.0, [], 0, None
    for n, count in enumerate(COUNTS):
        words = timed[first:first + count]
        first += count
        here = [(w, a + shift, b + shift) for w, a, b in words]
        if onset is not None and here:  # the word after a pause starts where the voice really comes back
            here[0] = (here[0][0], onset, max(here[0][2], onset + 0.1))
            onset = None
        moved += here
        gap = PAUSES[n] if n < len(PAUSES) else 0
        if not gap or not words:
            continue
        run = gap_after(runs, words[-1], timed[first] if first < len(timed) else None, total)
        if run is None or int(run[0] * rate) < done:
            PAUSES[n] = 0.0
            sv.note('pause left out', 'scene %d: no clean silence after the line' % (n + 1))
            continue
        cut = min(run[0] + 0.03, total)
        back = max(cut, run[1] - 0.05) if first < len(timed) else total
        here_cut = int(cut * rate)
        out += [data[done * width:here_cut * width], b'\0' * (int(gap * rate) * width)]
        PAUSE_AT[n] = cut + shift
        word, a, b = moved[-1]
        moved[-1] = (word, min(a, PAUSE_AT[n]), min(b, PAUSE_AT[n]))
        shift += gap - (back - cut)
        done = int(back * rate)
        if first < len(timed):
            onset = run[1] + shift
    out.append(data[done * width:])
    with wave.open(str(voice), 'wb') as w:
        w.setparams(params)
        w.writeframes(b''.join(out))
    return moved


def tts(text, style, out):
    _tts(text, style, out)
    if not any(PAUSES):
        return
    try:
        lang = 'hi' if re.search('[\u0900-\u097f]', text) else 'en'
        timed = _word_times(text.split(), fx.probe(out)[2], out, lang)
        TIMES[:] = timed
        TIMES[:] = add_pauses(out, timed)
    except Exception as e:  # noqa
        PAUSE_AT.clear()
        sv.note('pauses left out', e)


def word_times(words, dur, voice, lang):
    HEARD[:] = TIMES or _word_times(words, dur, voice, lang)
    return list(HEARD)


# ------------------------------------------------------------------ mixing
_mix = polish.mix_sounds


def loop(a, length):
    """Repeat a clip up to the length, blending each join."""
    join = min(len(a) // 4, RATE // 4)
    out = a.copy()
    while len(out) < length:
        ramp = np.linspace(0, 1, join, dtype=np.float32)
        mixed = out[len(out) - join:] * (1 - ramp) + a[:join] * ramp
        out = np.concatenate([out[:len(out) - join], mixed, a[join:]])
    return out[:length]


def find_word(words, key):
    """Position of the spoken word that holds the trigger word, or None."""
    clean = lambda t: re.sub(r'[^\w\u0900-\u097f]', '', str(t or ''))
    key = clean(key)
    return next((i for i, (w, _, _) in enumerate(words) if key and key in clean(w)), None)


def window(bed):
    """(start, end) in seconds: the phrase from `on` to `until` or for `dur`, else whole scenes."""
    first = bed['scene']
    last = min(first + bed['span'], len(polish.BOUNDS)) - 1
    start = polish.BOUNDS[first - 1] if first else 0.0
    end = polish.BOUNDS[last]
    before = sum(COUNTS[:first])
    words = HEARD[before:before + sum(COUNTS[first:last + 1])]
    at = 0
    if bed.get('on'):
        found = find_word(words, bed['on'])
        if found is None:
            sv.note('trigger word not found', bed['on'])
        else:
            at = found
            start = max(start, words[at][1] - 0.15)
    if bed.get('until'):
        found = find_word(words[at:], bed['until'])
        if found is None:
            sv.note('trigger word not found', bed['until'])
        else:
            end = min(end, words[at + found][2] + 0.35)
    elif bed.get('dur'):
        end = min(end, start + float(bed['dur']))
    return start, end


def mix_sounds(voice, items, out):
    normal = polish.MAX_SOUND
    placed = []
    for path, at, vol in items:
        req = META.get(str(path)) or {}
        if req.get('at') == 'pause' and req.get('scene') in PAUSE_AT:
            at = PAUSE_AT[req['scene']]
        placed.append((path, at, vol, req.get('role') == 'meme'))
    result = voice
    try:
        # meme sounds may run longer than ordinary effects
        for longer in (False, True):
            group = [(p, a, v) for p, a, v, meme in placed if meme == longer]
            if group:
                polish.MAX_SOUND = MEME_SECONDS if longer else normal
                result = _mix(result, group, Path(str(out) + ('.meme.wav' if longer else '.fx.wav')))
    finally:
        polish.MAX_SOUND = normal
    beds = [b for b in BEDS if PICKED.get(b['id'], (None,))[0]]
    if not beds or not polish.BOUNDS:
        return result
    try:
        mix = polish.samples(result)
        level = polish.voice_level(polish.samples(voice))
        for b in beds:
            begin, stop = window(b)
            i, j = int(begin * RATE), min(len(mix), int(stop * RATE))
            clip = polish.samples(PICKED[b['id']][0], 40)
            heard = np.nonzero(np.abs(clip) > 0.02)[0]
            clip = clip[heard[0]:] if len(heard) else clip[:0]  # start on the sound, not on silence
            if j - i < RATE // 2 or len(clip) < RATE // 10:
                continue
            bed = loop(clip, j - i) if len(clip) >= RATE // 2 else np.pad(clip, (0, max(0, j - i - len(clip))))[:j - i]
            rms = polish.voice_level(bed)
            want = min(2.5, max(0.3, float(b.get('volume') or 0.4) / 0.4))
            under = HIT_UNDER_DB if b.get('on') else BED_UNDER_DB
            bed = bed * min(level * 10 ** (under / 20) / max(rms, 1e-6) * want, 12.0)
            rise = min(len(bed) // 4, RATE // 20 if b.get('on') else RATE // 2)
            fall = min(len(bed) // 3, RATE // 2)
            bed[:rise] *= np.linspace(0, 1, rise, dtype=np.float32)
            bed[len(bed) - fall:] *= np.linspace(1, 0, fall, dtype=np.float32)
            mix[i:j] += bed
        with wave.open(str(out), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
        return out
    except Exception as e:  # noqa
        sv.note('background sound', e)
        return result


# ------------------------------------------------------------------ hooks
_make = sv.make


def make(pkg, report):
    try:
        # known even if the sound plan fails, so the cuts still follow the words
        COUNTS[:] = [len(s['narration'].split()) for s in pkg['scenes'] if str(s.get('narration', '')).strip()]
        reqs, counts = plan(pkg)
        COUNTS[:] = counts
        sv.TMP.mkdir(parents=True, exist_ok=True)
        choose(reqs)
    except Exception as e:  # noqa
        sv.note('sounds', e)
    _make(pkg, report)
    if ROWS:
        report += ['', 'Sounds:', '| scene | use | asked for | chosen | how |', '|---|---|---|---|---|'] + ROWS


web.visit = visit
fx.mix_sounds = mix_sounds
sv.make, sv.find_sound, sv.tts, sv.word_times = make, find_sound, tts, word_times

if __name__ == '__main__':
    sv.main()
