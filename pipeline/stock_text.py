"""Animated text stamp: rays burst out, a tilted banner slams in and shakes, sparks fly. Saved as a transparent .mov."""
import math
import random
import re
import subprocess

from PIL import Image, ImageDraw

COLOURS = [(230, 36, 54), (255, 150, 0), (124, 58, 237), (0, 150, 120)]
PLACES = {'top': 0.2, 'center': 0.5, 'lower': 0.75}
WHITE = (255, 255, 255)


def put(canvas, src, cx, cy):
    """Lay src centred on (cx, cy); parts outside the frame are cut off."""
    x, y = int(cx - src.width / 2), int(cy - src.height / 2)
    left, top = max(0, -x), max(0, -y)
    if left < src.width and top < src.height and x < canvas.width and y < canvas.height:
        canvas.alpha_composite(src, (max(0, x), max(0, y)), (left, top))


def banner(text, font, width, height, colour, ink=WHITE):
    """The tilted plate with the words on it. Hindi and Latin runs each get a font that has their letters."""
    runs = re.findall(r'[\u0900-\u097f]+|[^\u0900-\u097f]+', ' '.join(str(text).split()))
    size = min(width, height) // 7
    while True:
        edge = max(3, size // 14)
        fonts = [font(r, size) for r in runs]
        tw = sum(f.getlength(r) for r, f in zip(runs, fonts)) + edge * 2
        if tw <= width * 0.72 or size <= 36:
            break
        size -= 6
    boxes = [f.getbbox(r, anchor='ls', stroke_width=edge) for r, f in zip(runs, fonts)]
    top, bottom = min(b[1] for b in boxes), max(b[3] for b in boxes)
    tw, th = int(tw), int(bottom - top)
    w, h = tw + size * 2, th + size
    im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    slant = size // 2
    shape = [(slant, 0), (w, 0), (w - slant, h), (0, h)]
    d.polygon([(x + 22, y + 22) for x, y in shape], fill=(0, 0, 0, 150))
    d.polygon(shape, fill=colour + (255,))
    d.line(shape + [shape[0]], fill=(255, 255, 255, 255), width=max(6, size // 12), joint='curve')
    x, base = (w - tw) / 2 + edge, (h - th) / 2 - top
    stroke = (10, 10, 10) if sum(ink) > 200 else WHITE  # dark letters get a light edge
    for r, f in zip(runs, fonts):
        d.text((x, base), r, font=f, anchor='ls', fill=ink + (255,), stroke_width=edge, stroke_fill=stroke + (255,))
        x += f.getlength(r)
    return im


def rays(radius):
    im = Image.new('RGBA', (radius * 2, radius * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for a in range(0, 360, 24):
        d.pieslice((0, 0, radius * 2 - 1, radius * 2 - 1), a, a + 10, fill=(255, 214, 10, 125))
    fade = Image.radial_gradient('L').resize(im.size).point(lambda v: max(0, 255 - int(v * 1.4)))
    alpha = Image.composite(fade, Image.new('L', im.size, 0), im.getchannel('A').point(lambda v: 255 if v else 0))
    im.putalpha(alpha)
    return im


def render(text, out, seconds, width, height, fps, font, place='lower', number=0, colour=None, ink=None, spot=None):
    """`colour` is the plate, `ink` the letters, `spot` an exact (x, y) from 0 to 1 instead of `place`."""
    seconds = max(0.8, float(seconds))
    plate = banner(text, font, width, height, colour or COLOURS[number % len(COLOURS)], ink or WHITE)
    burst = rays(int(max(plate.width * 0.65, plate.height * 1.7)))
    cx, cy = width / 2, height * PLACES.get(place, PLACES['lower'])
    if spot:  # kept inside the frame
        halfw, halfh = min(width, plate.width) / 2, min(height, plate.height) / 2
        cx = min(width - halfw, max(halfw, width * spot[0]))
        cy = min(height - halfh, max(halfh, height * spot[1]))
    rnd = random.Random(text)
    sparks = [(rnd.uniform(0, 6.283), rnd.uniform(0.5, 1.5), rnd.randint(5, 13)) for _ in range(26)]
    proc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s',
                             '%dx%d' % (width, height), '-r', str(fps), '-i', '-', '-c:v', 'qtrle', str(out)],
                            stdin=subprocess.PIPE)
    for i in range(int(seconds * fps)):
        t, left = i / fps, seconds - i / fps
        if t < 0.12:
            scale = 2.3 - 1.45 * t / 0.12
        elif t < 0.22:
            scale = 0.85 + 0.15 * (t - 0.12) / 0.1
        else:
            scale = 1 + 0.018 * math.sin((t - 0.22) * 8)
        if left < 0.14:
            scale *= max(0.08, left / 0.14)
        frame = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        if t >= 0.1 and left > 0.14:
            grow = min(1.0, 0.4 + (t - 0.1) / 0.25)
            glow = burst.rotate(t * 45, resample=Image.BILINEAR)
            glow = glow.resize((int(glow.width * grow), int(glow.height * grow)))
            put(frame, glow, cx, cy)
        shake = 4 * math.sin(t * 65) * max(0.0, 1 - (t - 0.12) / 0.3) if t > 0.12 else 0
        top = plate.resize((max(2, int(plate.width * scale)), max(2, int(plate.height * scale))), Image.BICUBIC)
        put(frame, top.rotate(4 + shake, resample=Image.BICUBIC, expand=True), cx, cy)
        if 0.12 <= t < 0.65:
            d = ImageDraw.Draw(frame)
            age = t - 0.12
            for angle, speed, r in sparks:
                reach = 0.5 + speed * age * 1.5
                x = cx + math.cos(angle) * plate.width * 0.5 * reach
                y = cy + math.sin(angle) * plate.height * reach
                s = r * (1 - age / 0.53)
                d.polygon([(x, y - s * 2), (x + s / 2, y), (x, y + s * 2), (x - s / 2, y)], fill=(255, 255, 255, 235))
                d.polygon([(x - s * 2, y), (x, y - s / 2), (x + s * 2, y), (x, y + s / 2)], fill=(255, 230, 60, 235))
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait(timeout=600) != 0:
        raise RuntimeError('ffmpeg could not write the text stamp')
    return out
