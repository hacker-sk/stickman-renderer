"""On top of stock_control.py: genre presets, frames and overlays chosen per clip, long narration voiced in parts, and
colour and position for on-screen text. Fields are described in jobs/stock_preset.md.
Run: python pipeline/stock_preset.py jobs/stock.json"""
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_control as control  # noqa: E402  (installs the earlier layers)
from pipeline import stock_director as director  # noqa: E402
from pipeline import stock_fixes as fixes  # noqa: E402
from pipeline import stock_text  # noqa: E402

sync, dress, snd, sv, fx = control.sync, control.dress, control.snd, control.sv, control.fx

FUN = ('comedy', 'roast', 'compilation')  # automatic frames and overlays are on by default only for these
ALIASES = {'meme': 'comedy', 'fun': 'comedy', 'funny': 'comedy', 'entertainment': 'comedy', 'stories': 'story',
           'weather': 'education'}
ANY_PEOPLE = 'Any viewers. People, places and objects must match the time and country the line is about.'
PRESETS = {
    'documentary': {'looks': [], 'transition': 'cut', 'shot_max': 4.5, 'audience': ANY_PEOPLE,
                    'voice_style': 'Calm, measured documentary narration: clear and informative, no hype.',
                    'sound_tone': 'This is a documentary: wants real, natural, restrained sound. Cartoon or meme '
                                  'sounds score 0-3'},
    'history': {'looks': ['warm', 'vignette'], 'transition': 'fade', 'shot_max': 4.5, 'audience': ANY_PEOPLE,
                'voice_style': 'Grave, vivid history storytelling at a steady pace.',
                'sound_tone': 'This is history: wants serious, period-fitting sound. Modern or meme sounds score 0-3'},
    'story': {'looks': ['vignette'], 'transition': 'fade', 'shot_max': 4.0,
              'voice_style': 'Warm, engaging storyteller with suspense before each turn.',
              'sound_tone': 'This is a story: wants sound that follows the mood of the line, not joke sounds'},
    'education': {'looks': [], 'transition': 'cut', 'shot_max': 4.0,
                  'voice_style': 'Friendly, clear teacher; stress the key terms.',
                  'sound_tone': 'This is an explainer: wants light, clean, sparing sound'},
    'thriller': {'looks': ['cold', 'dark', 'vignette'], 'transition': 'fade', 'shot_max': 4.0,
                 'voice_style': 'Low, tense, slowly building suspense.',
                 'sound_tone': 'This is a thriller: wants tense, low, suspenseful sound, no joke sounds'},
}
KEYS = {'looks', 'transition', 'shot_max', 'audience', 'voice_style', 'sound_tone', 'auto_frames', 'text'}
NAMES = {'white': '#FFFFFF', 'black': '#000000', 'yellow': '#FFE600', 'red': '#E62436', 'orange': '#FF9600',
         'green': '#009678', 'blue': '#1E6FE0', 'purple': '#7C3AED', 'pink': '#EC4899'}
CLIPS = {}  # (scene, cut or None) -> what that scene or cut says about frames
TEXT = {}   # text settings for the whole video
TONE = [None]
PART_WORDS, LIMIT_MINUTES = 220, 350
SPOKEN = {}


# ------------------------------------------------------------------ frames and overlays, clip by clip
def wish(x):
    """True: give this one a frame or overlay. False: keep it bare. An overlay's name: use that one.
    'named': a frame is named and the earlier layers handle it. None: nothing said, the default applies."""
    frame = str(x.get('frame') or '').strip().lower()
    if frame in ('auto', 'none'):
        return frame == 'auto'
    if frame in dress.OVER:
        return frame
    if frame:
        if frame not in dress.DRAWN and frame not in dress.GREEN:
            sv.note('frame', 'unknown name: ' + frame)
            return None
        return 'named'
    value = x.get('auto_frames')
    return None if value is None else bool(value)


_shot = sync._shot


def clip_shot(src, kind, frames, out, move='slow_in', focus=(.5, .5), hit=0.3, looks=(), transition='cut'):
    args = (src, kind, frames, out, move, focus, hit)
    m = re.match(r's(\d+)_\d+\.mp4(?:\.(\d+)_)?', Path(out).name)
    if not m:
        return _shot(*args, looks, transition)
    n = int(m.group(1))
    said = None if m.group(2) is None else CLIPS.get((n, int(m.group(2))))
    if said is None:
        said = CLIPS.get((n, None))
    if said is None or said == 'named':
        return _shot(*args, looks, transition)
    if said in dress.OVER and not dress.find(said):
        control.once(said, 'no such overlay found, clip left bare')
        said = False
    looks = list(looks)
    if any(x.startswith('frame:') for x in looks):  # the frame its scene named is not for this clip
        looks = [x for x in looks if x != 'tv' and not x.startswith('frame:')]
    looks = looks + ['tv'] if said else [x for x in looks if x != 'tv']  # 'tv' = dress it, moving or not
    auto, rotation = control.AUTO.get(n, True), list(dress.ORDER)
    control.AUTO[n] = said is not False
    if said in dress.OVER:
        dress.ORDER[:] = [said]
    try:
        return _shot(*args, looks, transition)
    finally:
        control.AUTO[n] = auto
        dress.ORDER[:] = rotation


# ------------------------------------------------------------------ text colour and position
def rgb(value):
    if not value:
        return None
    text = NAMES.get(str(value).strip().lower(), str(value).strip())
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', text):
        sv.note('text colour', 'not understood: %s' % value)
        return None
    return tuple(int(text[i:i + 2], 16) for i in (1, 3, 5))


def spot(value):
    """[x, y] from 0 to 1, or None."""
    try:
        if isinstance(value, (list, tuple)):
            return min(1.0, max(0.0, float(value[0]))), min(1.0, max(0.0, float(value[1])))
    except (IndexError, TypeError, ValueError):
        sv.note('text position', 'not understood: %s' % (value,))
    return None


_layer = sv.layer_asset


def layer_asset(l, line, audience):
    if l.get('kind') == 'stamp' and (l.get('color') or l.get('bg') or l.get('xy')):
        fixes.STAMPS[0] += 1
        out = sv.TMP / ('stamp_%02d.mov' % fixes.STAMPS[0])
        stock_text.render(l['text'], out, l.get('dur') or 2.0, fx.W, fx.H, fx.FPS, director.font, l.get('place'),
                          fixes.STAMPS[0] - 1, rgb(l.get('bg')), rgb(l.get('color')), l.get('xy'))
        return out, 'pip', None, director.CARD
    return _layer(l, line, audience)


_graphic = sv.graphic


def graphic(l, t0, t1, focus):
    event = _graphic(l, t0, t1, focus)
    colour = rgb(l.get('color') or TEXT.get('color')) if l.get('kind') == 'text' else None
    if colour:
        event = event.replace('{\\an5', '{\\an5\\1c&H%02X%02X%02X&' % colour[::-1])
    return event


_subtitles = sv.subtitles


def subtitles(words, extra, path, show_captions):
    _subtitles(words, extra, path, show_captions)
    colour = rgb(TEXT.get('caption_color'))
    align = {'top': 8, 'center': 5, 'lower': 2}.get(str(TEXT.get('caption_pos') or ''))
    if not colour and not align:
        return
    lines = path.read_text(encoding='utf-8').split('\n')
    for i, line in enumerate(lines):
        if line.startswith('Style: c,'):
            f = line.split(',')
            if colour:
                f[3] = '&H00%02X%02X%02X' % colour[::-1]
            if align:
                f[9] = str(align)
            lines[i] = ','.join(f)
    path.write_text('\n'.join(lines), encoding='utf-8')


# ------------------------------------------------------------------ long narration, voiced in parts
def parts_of(text, counts, limit=PART_WORDS):
    """The narration in pieces of at most `limit` words, cut where scenes end (else where sentences end)."""
    words = text.split()
    if len(words) <= limit:
        return [text]
    if sum(counts) == len(words):
        units, i = [], 0
        for c in counts:
            units.append(words[i:i + c])
            i += c
    else:
        units = [s.split() for s in re.split(r'(?<=[.?!\u0964])\s+', text.strip())]
    out, cur = [], []
    for u in units:
        if cur and len(cur) + len(u) > limit:
            out.append(cur)
            cur = []
        cur = cur + u
        while len(cur) > limit:
            out.append(cur[:limit])
            cur = cur[limit:]
    if cur:
        out.append(cur)
    return [' '.join(p) for p in out]


_speak = sv.render_hindi.gemini_tts_audio


def speak(text, voice, model, style):
    parts = parts_of(text, snd.COUNTS)
    if len(parts) == 1:
        return _speak(text, voice, model, style)
    sv.log('long narration: voiced in %d parts' % len(parts))
    for part in parts:
        if (model, part) in SPOKEN:  # a part that worked is not asked for again
            continue
        for attempt in (1, 2, 3):
            try:
                pcm = _speak(part, voice, model, style)
                secs, n = len(pcm) / 48000.0, len(part.split())
                if not n * 0.18 <= secs <= n * 0.8 + 5:
                    raise RuntimeError('a part is %.1f s for %d words' % (secs, n))
                SPOKEN[(model, part)] = pcm
                break
            except Exception as e:  # noqa
                if attempt == 3:
                    raise
                sv.log('voice part failed, trying again:', str(e)[:160])
                time.sleep(20)
    return (b'\0' * 12000).join(SPOKEN[(model, p)] for p in parts)  # 0.25 s between parts


# ------------------------------------------------------------------ read the package
def settings(pkg):
    CLIPS.clear()
    TEXT.clear()
    asked = str(pkg.get('genre') or '').strip().lower()
    genre = ALIASES.get(asked, asked) or 'general'
    if genre not in sv.GENRES and genre not in PRESETS:
        sv.note('genre', 'not known, general used: ' + asked)
        genre = 'general'
    pkg['genre'] = genre
    own = pkg.get('preset') or {}
    for key in set(own) - KEYS:
        sv.note('preset', 'unknown setting ' + str(key))
    preset = dict(PRESETS.get(genre, {}), **own)
    base = sv.GENRES.get(genre) or sv.GENRES['general']
    looks = list(preset.get('looks', base[0]))
    sv.GENRES[genre] = (looks, base[1], preset.get('transition', base[2]), base[3])
    if preset.get('shot_max'):
        pkg['timing'] = dict({'shot_max': preset['shot_max']}, **(pkg.get('timing') or {}))
    for key in ('voice_style', 'audience'):
        if preset.get(key) and not pkg.get(key):
            pkg[key] = preset[key]
    if pkg.get('auto_frames') is None:
        pkg['auto_frames'] = bool(preset.get('auto_frames', genre in FUN))
    TONE[0] = preset.get('sound_tone')
    TEXT.update(preset.get('text') or {})
    TEXT.update(pkg.get('text') or {})
    scenes = [s for s in pkg['scenes'] if not s.get('skip')]
    for n, s in enumerate(scenes):
        for j, x in [(None, s)] + list(enumerate(s.get('cuts') or [])):
            CLIPS[(n, j)] = wish(x)
        if s.get('frame') and s.get('look') is None:
            s['look'] = list(looks)  # naming a frame must not drop the genre's colour
        for l in s.get('layers') or []:
            if l.get('kind') == 'text':
                for key in ('color', 'bg', 'pos'):
                    if not l.get(key) and TEXT.get(key):
                        l[key] = TEXT[key]
                l['xy'] = spot(l.get('pos'))
    words = sum(len(str(s.get('narration') or '').split()) for s in scenes)
    seconds = words * 0.4
    sv.log('time check: %d words, about %d s of voice' % (words, seconds))
    if seconds * 68 / 109 > LIMIT_MINUTES:  # minutes of run per second of video, from the slowest run seen
        sv.note('long video', 'about %d min of voice: the run may pass the %d min job limit, split the package'
                % (seconds / 60, LIMIT_MINUTES))


_request = snd.request


def request(*args):
    if TONE[0]:
        sync.TONE[0] = TONE[0]
    return _request(*args)


_make = sv.make


def make(pkg, report):
    try:
        settings(pkg)
    except Exception as e:  # noqa
        sv.note('genre preset', e)
    _make(pkg, report)


sync._shot, snd.request = clip_shot, request
sv.layer_asset, sv.graphic, sv.subtitles, sv.make = layer_asset, graphic, subtitles, make
sv.render_hindi.gemini_tts_audio = speak

if __name__ == '__main__':
    sv.main()
