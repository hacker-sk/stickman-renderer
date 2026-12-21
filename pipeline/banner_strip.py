"""Promo banner strip under the captions of every Hindi Shorts reel (added 2026-12-21).

A looping slideshow that advertises the video service (assets/promo_banner_loop.mp4: five banner slides that slide in from the right, then a
closing slide back to the first one, so the loop has no jump). It is cropped to the banner area only (704 x 216 px, 30 fps, 531 frames,
about 17.7 s) and is drawn onto EVERY frame of the reel, from the first frame to the last, looping for as long as the reel lasts.

Where it sits: below the captions, with a clear gap. The captions are centred on the caption line (CFG['CAP_LAST_Y']) and grow up to three lines,
so the banner top is placed under the LOWEST point the longest caption of this reel can reach, plus BANNER_GAP px. The banner is scaled (same
shape, never stretched) to fit the room that is left: at most BANNER_MAX_W px wide and down to BANNER_BOTTOM_MARGIN px above the bottom edge.
When a picture window leaves too little room (a tall 4:5 picture; less than BANNER_MIN_H px) the banner is skipped for that reel and a log line says so.

Switches: the package key "banner": false (or env BANNER_OFF=1) turns it off for one reel. Nothing else is needed: it is on by default.
Installed by look_patch.install(), which wraps hov.CaptionTrack.draw (called once for every frame, after the picture is drawn).
"""
import os
import subprocess

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET = os.path.join(HERE, 'assets', 'promo_banner_loop.mp4')
SRC_W, SRC_H, SRC_FPS = 704, 216, 30
BANNER_MAX_W = 960             # px, the widest the banner may be on the 1080 px wide reel
BANNER_GAP = 45                # px between the lowest caption pixel and the banner top
BANNER_BOTTOM_MARGIN = 30      # px kept free below the banner
BANNER_MIN_H = 130             # a banner smaller than this is not shown
_TRUE = ('1', 'true', 'yes', 'y', 'on')


def enabled(payload):
    if os.environ.get('BANNER_OFF', '').strip().lower() in _TRUE:
        return False
    if isinstance(payload, dict) and 'banner' in payload:
        return str(payload.get('banner')).strip().lower() not in ('0', 'false', 'no', 'n', 'off', '')
    return os.path.exists(ASSET)


def caption_bottom(layouts, last_y):
    """Lowest y a caption can reach: the longest block (most lines, biggest size) of the reel, including the stroke and the 'settle' zoom."""
    low = last_y
    for size, _space, _widths, lines in layouts:
        line_h = int(size * 1.3)
        n = len(lines)
        last_cy = last_y - (n - 1) * line_h // 2 + (n - 1) * line_h
        low = max(low, last_cy + 0.72 * size + 6)
    return int(low)


def geometry(W, H, layouts, last_y):
    """(x, y, w, h) of the banner, or None when there is no room."""
    top = caption_bottom(layouts, last_y) + BANNER_GAP
    max_h = H - BANNER_BOTTOM_MARGIN - top
    s = min(BANNER_MAX_W / float(SRC_W), max_h / float(SRC_H))
    w, h = int(SRC_W * s) // 2 * 2, int(SRC_H * s) // 2 * 2
    if h < BANNER_MIN_H:
        return None
    return (W - w) // 2, top, w, h


def load_frames(w, h):
    """All loop frames scaled to w x h, as PIL images. Identical neighbours (the still slides) share one image object."""
    cmd = ['ffmpeg', '-loglevel', 'error', '-i', ASSET, '-vf', 'scale=%d:%d:flags=lanczos' % (w, h), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    size = w * h * 3
    frames, prev, prev_bytes = [], None, None
    for i in range(len(raw) // size):
        chunk = raw[i * size:(i + 1) * size]
        if chunk != prev_bytes:
            prev = Image.frombytes('RGB', (w, h), chunk)
            prev_bytes = chunk
        frames.append(prev)
    return frames


class Strip:
    def __init__(self, W, H, layouts, last_y, log=None):
        self.geo = geometry(W, H, layouts, last_y)
        self.frames = []
        if self.geo is None:
            if log:
                log('banner strip: not enough room under the captions, skipped for this reel')
            return
        x, y, w, h = self.geo
        self.frames = load_frames(w, h)
        if log:
            log('banner strip: %dx%d at x %d, y %d-%d, %d frames looping (captions end near y %d)' % (
                w, h, x, y, y + h, len(self.frames), y - BANNER_GAP))

    def paste(self, img, t):
        if not self.frames:
            return
        i = int(t * SRC_FPS + 1e-6) % len(self.frames)
        img.paste(self.frames[i], (self.geo[0], self.geo[1]))
