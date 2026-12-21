"""Captions inside the picture's bottom; one random promo banner below the picture. Installed by run_hindi.py after look_patch.

Banners: assets/promo_banner*.mp4 and assets/banners/*.mp4. One is picked for each reel.
"""
import glob
import os
import random
import subprocess

from pipeline import banner_strip

INSET = 30        # px between the lowest caption line and the bottom edge of the picture
GAP = 40          # px between the picture and the banner


def banners():
    a = os.path.join(banner_strip.HERE, 'assets')
    return sorted(glob.glob(os.path.join(a, 'promo_banner*.mp4')) + glob.glob(os.path.join(a, 'banners', '*.mp4')))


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
            log('banner: ' + os.path.basename(path))
        return orig_strip(W, H, layouts, last_y, log)

    hov.CaptionTrack.draw = draw
    banner_strip.Strip = strip
