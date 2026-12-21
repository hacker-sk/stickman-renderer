"""Look and sound switches for the Hindi Shorts renderer (render_hindi.py and render_hindi_overlay.py stay unchanged).

Installed by run_hindi.py, after music_picker.install(), the same way voice_patch is installed. Every switch is read from the payload
(the job file, which a chat package fills; see pipeline/package.py):

  background   plain BLACK portrait screen by default: black above and below the picture, the hook above the picture.
               Only when the payload says "random_bg": true (or "background": "random") is one of the artwork backgrounds picked at random.
  picture      the shape of the picture window comes from the package: "frame_ratio", else "gemini_ratio" (the shape of ONE final picture).
               Missing or 1:1 = the old 1080 x 1080 square (top edge at BLACK_SQUARE_TOP). A taller shape such as 4:5 = a 1080 x 1350 window
               CENTRED on the 1080 x 1920 screen (top and bottom bands are equal), with the hook in the top band and the captions in the bottom
               band. Taller than 4:5 is cut to 4:5 (MAX_PICTURE_H), so the hook and the captions always keep a band.
  captions     a little smaller than the old 88 px, placed just BELOW the picture (CAPTION_GAP px under its bottom edge),
               for both the black screen and the random backgrounds.
  hook         bigger, sits just ABOVE the picture (HOOK_GAP px over its top edge); its key words are drawn in a random highlight colour
               (the words named in the package hook "focus", else the longest one or two words).
  banner       the promo banner strip (pipeline/banner_strip.py) loops under the captions of every reel, from the first frame to the last.
  music        no background music by default. Only when the payload says "bgm": true is a song picked (by mood, music_picker.py).
"""
import json
import os
import random
import re

from PIL import Image, ImageDraw

BLACK_SQUARE_TOP = 340        # px from the top of the 1080 x 1920 frame to the top of a SQUARE picture (hook goes above it)
MAX_PICTURE_H = 1.25          # tallest picture window, as a multiple of the screen width: 1.25 = 4:5 (1080 x 1350)
CAPTION_GAP = 85              # px from the bottom edge of the picture to the middle of the (first) caption line
CAPTION_SIZES = (62, 58, 54, 50, 46)     # was 88 down to 56, then 50 down to 34
CAPTION_STROKE = 6
HOOK_MAX_SIZE = 92            # was 78
HOOK_GAP = 36                 # px between the bottom of the hook text and the top edge of the picture
HOOK_STROKE = 6
_TRUE = ('1', 'true', 'yes', 'y', 'on')


def _flag(v):
    if isinstance(v, bool):
        return v
    return str(v if v is not None else '').strip().lower() in _TRUE


def wants_random_bg(payload):
    if not isinstance(payload, dict):
        return False
    return _flag(payload.get('random_bg')) or str(payload.get('background') or '').strip().lower() == 'random'


def wants_bgm():
    """True only when the job asks for music. render_hindi.main() puts the job (without the scene texts) in the PAYLOAD variable."""
    try:
        payload = json.loads(os.environ.get('PAYLOAD') or '{}')
    except ValueError:
        return False
    return isinstance(payload, dict) and (_flag(payload.get('bgm')) or _flag(payload.get('music')))


def window_ratio(payload):
    """(width, height) of the picture shape named in the package ("frame_ratio", else "gemini_ratio"), or None when there is none."""
    if not isinstance(payload, dict):
        return None
    m = re.match(r'^\s*(\d+)\s*:\s*(\d+)\s*$', str(payload.get('frame_ratio') or payload.get('gemini_ratio') or ''))
    if not m:
        return None
    a, b = int(m.group(1)), int(m.group(2))
    return (a, b) if a > 0 and b > 0 else None


def window_height(w, ratio):
    """Height of the picture window of width w. No ratio, square or wider = the old square (height w). Taller = w * h / w, at most 4:5."""
    if not ratio or ratio[1] <= ratio[0]:
        return w
    return min(int(round(w * ratio[1] / float(ratio[0]))), int(round(w * MAX_PICTURE_H)))


def window_top(w, h, ph):
    """Top edge of the picture window: the old fixed top for a square, the exact vertical centre of the screen for a taller picture."""
    if ph == w:
        return min(BLACK_SQUARE_TOP, max(0, h - w - 200))
    return max(0, (h - ph) // 2)


def black_layout(w, h, ratio=None):
    ph = window_height(w, ratio)
    top = window_top(w, h, ph)
    return {'bg': Image.new('RGB', (w, h), (0, 0, 0)), 'box': (0, top, w, top + ph), 'pw': w, 'ph': ph, 'hook_h': top}


def key_indices(hov, tokens, focus):
    """Which hook words get the colour: the words of the package hook focus, else the longest one or two words."""
    fw = [hov._norm(x) for x in str(focus or '').split() if hov._norm(x)]
    idx = set(i for i, t in enumerate(tokens) if hov._norm(t) in fw) if fw else set()
    if idx:
        return idx
    order = sorted(range(len(tokens)), key=lambda i: -len(hov._norm(tokens[i])))
    n = 1 if len(tokens) <= 3 else 2
    return set(i for i in order[:n] if len(hov._norm(tokens[i])) >= 3)


def install_hook(hov):
    orig_init = hov.HookOverlay.__init__

    def hook_init(self, line, focus=''):
        self.img = None
        self.focus = focus
        if not line:
            return
        try:
            self.img = self._build(line)
            hov._log('hook:', line)
        except Exception as e:  # noqa
            hov._log('hook skipped:', str(e)[:150])

    def hook_build(self, line):
        W, top_h = hov.CFG['W'], hov.CFG['HOOK_H']
        custom = hov.CFG.get('custom_font') or ''
        fp = custom or hov._hook_font_path()
        latin_fp = hov._hook_font_path()
        tokens = line.split(' ')
        max_w = hov.CFG['PW'] - 90
        chosen = None
        for size in range(HOOK_MAX_SIZE, 35, -3):
            fonts = [hov._font(latin_fp if (custom and hov._font_kind(t) == 'latin') else fp, size) for t in tokens]
            space = size * 0.30
            wid = [fonts[i].getlength(t) for i, t in enumerate(tokens)]
            lh = int(size * 1.3)

            def width(a, b):
                return sum(wid[a:b]) + space * (b - a - 1)

            n = len(tokens)
            if width(0, n) <= max_w and lh <= top_h - 40:
                chosen = (fonts, size, space, wid, [(0, n)], lh)
                break
            best = None
            for cut in range(1, n):
                m = max(width(0, cut), width(cut, n))
                if best is None or m < best[0]:
                    best = (m, cut)
            if best and best[0] <= max_w and 2 * lh <= top_h - 24:
                chosen = (fonts, size, space, wid, [(0, best[1]), (best[1], n)], lh)
                break
        if not chosen:
            raise RuntimeError('hook does not fit')
        fonts, size, space, wid, spans, lh = chosen
        keys = key_indices(hov, tokens, getattr(self, 'focus', ''))
        pool = [c for c in hov.HIGHLIGHTS if c != hov.STATE.get('hl')] or list(hov.HIGHLIGHTS)
        key_colour = random.choice(pool)
        hov._log('hook key words:', [tokens[i] for i in sorted(keys)], 'colour', key_colour)
        layer = Image.new('RGBA', (W, top_h), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        block = lh * len(spans)
        bottom = max(block + 4, top_h - HOOK_GAP)          # the text block ends HOOK_GAP px above the picture
        y_first = bottom - block + lh / 2.0
        for li, (a, b) in enumerate(spans):
            tw = sum(wid[a:b]) + space * (b - a - 1)
            x = (W - tw) / 2
            cy = y_first + li * lh
            for i in range(a, b):
                colour = key_colour if i in keys else hov.HOOK_WHITE
                d.text((x, cy), tokens[i], font=fonts[i], fill=colour, anchor='lm', stroke_width=HOOK_STROKE, stroke_fill=hov.OUTLINE)
                x += wid[i] + space
        return layer

    hov.HookOverlay.__init__ = hook_init
    hov.HookOverlay._build = hook_build


def install_picture_fit(hov):
    """render_hindi.make_images cuts every picture to a square canvas (hov.fit_square). For a taller picture window the canvas gets the shape
    of the window instead (same width, taller), so a 4:5 Gemini panel fills the 1080 x 1350 window without losing its sides. The motion
    code (hov.view_frame) already cuts a window of the right shape out of any canvas."""
    orig_fit = hov.fit_square

    def fit_window(img, size=None):
        pw, ph = hov.CFG.get('PW'), hov.CFG.get('PH')
        if not pw or not ph or pw == ph:
            return orig_fit(img, size)
        cw = size or hov.CANVAS
        ch = int(round(cw * ph / float(pw)))
        img = img.convert('RGB')
        target = pw / float(ph)
        iw, ih = img.size
        if iw / float(ih) > target:                      # wider than the window: trim the sides evenly
            nw = int(round(ih * target))
            left = (iw - nw) // 2
            img = img.crop((left, 0, left + nw, ih))
        else:                                            # taller than the window: trim a little more at the bottom (subjects sit higher)
            nh = int(round(iw / target))
            top = int((ih - nh) * 0.4)
            img = img.crop((0, top, iw, top + nh))
        return img.resize((cw, ch), Image.LANCZOS)

    hov.fit_square = fit_window


def reshape_layout(hov, lay, w, h, ratio, payload):
    """Artwork backgrounds are built with a square window. For a taller picture the window is made taller and centred, and the hook and the
    caption line are moved to match."""
    ph = window_height(w, ratio)
    top = window_top(w, h, ph)
    lay['box'] = (0, top, w, top + ph)
    lay['pw'], lay['ph'], lay['hook_h'] = w, ph, top
    hov.CFG.update(PW=w, PH=ph, HOOK_H=top, CAP_LAST_Y=top + ph + CAPTION_GAP)
    line, focus = hov.hook_text(payload)
    hov.STATE['hook'] = hov.HookOverlay(line, focus)


def install(rh):
    hov = rh.hov
    hov.CAPTION_SIZES = CAPTION_SIZES
    hov.CAPTION_FROM_BOTTOM = -CAPTION_GAP          # the caption sits CAPTION_GAP px below the picture (the original code centred it on the edge)

    orig_init = hov.CaptionTrack.__init__

    def caption_init(self, words):
        orig_init(self, words)
        self.stroke = CAPTION_STROKE

    hov.CaptionTrack.__init__ = caption_init

    # promo banner strip under the captions, on every frame (pipeline/banner_strip.py)
    orig_draw = hov.CaptionTrack.draw

    def caption_draw(self, img, t):
        orig_draw(self, img, t)
        strip = getattr(self, '_banner', None)
        if strip is None:
            try:
                from pipeline import banner_strip
                try:
                    payload = json.loads(os.environ.get('PAYLOAD') or '{}')
                except ValueError:
                    payload = {}
                if banner_strip.enabled(payload):
                    strip = banner_strip.Strip(hov.CFG['W'], hov.CFG['H'], self.layout, hov.CFG['CAP_LAST_Y'], rh.log)
                else:
                    hov._log('banner strip: off (package key banner or BANNER_OFF)')
                    strip = False
            except Exception as e:  # noqa
                hov._log('banner strip not shown: ' + str(e)[:150])
                strip = False
            self._banner = strip
        if strip:
            strip.paste(img, t)

    hov.CaptionTrack.draw = caption_draw

    try:
        install_hook(hov)
    except Exception as e:  # noqa
        hov._log('hook patch not installed, the old hook is used: ' + str(e)[:150])

    try:
        install_picture_fit(hov)
    except Exception as e:  # noqa
        hov._log('picture fit patch not installed, pictures are cut square: ' + str(e)[:150])

    orig_setup = hov.setup

    def setup(payload, w, h, here, font_fn, log_fn):
        ratio = window_ratio(payload)
        if wants_random_bg(payload):
            if log_fn:
                log_fn('background: random artwork (the payload asked for random_bg)')
            lay = orig_setup(payload, w, h, here, font_fn, log_fn)
            if lay and window_height(w, ratio) != w:
                try:
                    reshape_layout(hov, lay, w, h, ratio, payload)
                    if log_fn:
                        log_fn('picture window: %dx%d centred at y %d-%d (package ratio %d:%d)' % (
                            lay['pw'], lay['ph'], lay['box'][1], lay['box'][3], ratio[0], ratio[1]))
                except Exception as e:  # noqa
                    if log_fn:
                        log_fn('picture window reshape failed, keeping the square window: ' + str(e)[:150])
            return lay
        try:
            lay = black_layout(w, h, ratio)
            hov.CFG.update(W=w, H=h, HERE=here, font=font_fn, log=log_fn)
            hov.STATE['layout'] = lay
            hov.STATE['hook'] = None
            hov.CFG['custom_font'] = hov.pick_custom_font(here, log_fn)
            hov.STATE['hl'] = random.choice(hov.HIGHLIGHTS)
            hov.CFG.update(PW=lay['pw'], PH=lay['ph'], HOOK_H=lay['hook_h'], HOOK_Y_OFFSET=14,
                           CAP_LAST_Y=lay['box'][3] + CAPTION_GAP)
            line, focus = hov.hook_text(payload)
            hov.STATE['hook'] = hov.HookOverlay(line, focus)
            if log_fn:
                log_fn('background: plain black, picture %dx%d at y %d-%d (%s), hook above, captions below it' % (
                    lay['pw'], lay['ph'], lay['box'][1], lay['box'][3],
                    ('package ratio %d:%d, centred' % ratio) if lay['ph'] != lay['pw'] else 'square'))
            return lay
        except Exception as e:  # noqa
            if log_fn:
                log_fn('black background setup failed, using the artwork backgrounds instead: ' + str(e)[:150])
            return orig_setup(payload, w, h, here, font_fn, log_fn)

    hov.setup = setup

    orig_pick = rh.pick_music

    def pick_music(mood):
        if not wants_bgm():
            hov._log('music: off, the payload did not ask for bgm')
            return None, ''
        return orig_pick(mood)

    rh.pick_music = pick_music
