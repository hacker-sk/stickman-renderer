"""Captions inside the picture's bottom; one random promo banner below the picture. Installed by run_hindi.py after look_patch.

Banners: assets/promo_banner*.mp4 and assets/banners/*.mp4. One is picked for each reel.
The banner is not shown at the start (it hurts retention): it slides in from the right after BANNER_DELAY_S seconds
(env BANNER_DELAY_S), then loops until the end of the reel.
"""
import glob
import os
import random
import subprocess

from pipeline import banner_strip

INSET = 30        # px between the lowest caption line and the bottom edge of the picture
GAP = int(os.environ.get('BANNER_GAP', '110') or 110)   # px between the picture and the banner (was 40, then 80)
DELAY_S = float(os.environ.get('BANNER_DELAY_S', '8') or 8)   # seconds before the banner slides in
SLIDE_S = 0.6     # seconds the slide-in takes


def banners():
    a = os.path.join(banner_strip.HERE, 'assets')
    return sorted(glob.glob(os.path.join(a, 'promo_banner*.mp4')) + glob.glob(os.path.join(a, 'banners', '*.mp4')))


def slide_x(gx, width, dt):
    """x of the banner dt seconds after it starts: slides in from the right edge, fast first, then easing to rest at gx."""
    p = min(1.0, max(0.0, dt / SLIDE_S))
    ease = 1 - (1 - p) ** 3
    return int(round(gx + (width - gx) * (1 - ease)))


def delayed_paste(s):
    """Replace s.paste: nothing before DELAY_S, then slide in and loop from the first slide."""
    def paste(img, t):
        if not s.frames:
            return
        dt = t - DELAY_S
        if dt < 0:
            return
        i = int(dt * banner_strip.SRC_FPS + 1e-6) % len(s.frames)
        img.paste(s.frames[i], (slide_x(s.geo[0], img.width, dt), s.geo[1]))
    s.paste = paste
    return s


def install(rh):
    hov = rh.hov
    orig_draw = hov.CaptionTrack.draw
    orig_strip = banner_strip.Strip

    def draw(self, img, t):
        lay = hov.STATE.get('layout')
        if lay:
            for i, ch in enumerate(self.chunks):
                nxt = self.chunks[i + 1][0][1] if i + 1 < len(self.chunks) else 1e9
                if ch[0][1] - 0.02 <= t < min(nxt, ch[-1][2] + 0.9):
                    size, lines = self.layout[i][0], self.layout[i][3]
                    line_h, more = int(size * 1.3), len(lines) - 1
                    hov.CFG['CAP_LAST_Y'] = lay['box'][3] - INSET - int(size * 0.6) - more * line_h + more * line_h // 2
                    break
        orig_draw(self, img, t)

    def strip(W, H, layouts, last_y, log=None):
        # SystemRandom, because the renderer seeds the global random generator
        path = random.SystemRandom().choice(banners())
        out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                              '-of', 'csv=p=0', path], stdout=subprocess.PIPE, check=True).stdout.decode()
        bottom = hov.STATE['layout']['box'][3]
        banner_strip.ASSET = path
        banner_strip.SRC_W, banner_strip.SRC_H = [int(v) for v in out.strip().split(',')[:2]]
        banner_strip.BANNER_GAP = GAP
        banner_strip.caption_bottom = lambda _layouts, _last_y: bottom     # place it under the picture
        if log:
            log('banner: %s (gap %d px under the picture, slides in after %.1f s)' % (os.path.basename(path), GAP, DELAY_S))
        return delayed_paste(orig_strip(W, H, layouts, last_y, log))

    hov.CaptionTrack.draw = draw
    banner_strip.Strip = strip
