"""House style on top of stock_video.py: no BGM, no glitch, footage chosen by score, few and meaningful layers.
Run: python pipeline/stock_director.py jobs/stock.json"""
import base64
import io
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_3d  # noqa: E402
from pipeline import stock_video as sv  # noqa: E402

fx, lib = sv.fx, sv.lib
SCORES = []
MIN_SCORE = 6

# calm defaults: hard cuts, slow moves, no automatic looks; effects only when a scene asks
for g, v in list(sv.GENRES.items()):
    sv.GENRES[g] = ([], ['slow_in', 'slow_out'], 'cut', v[3])
for table in (fx.LOOKS, fx.TRANSITIONS, fx.SOUNDS):
    table.pop('glitch', None)
DEAD = set()
_run_lib = sv.run_lib


def run_lib(item, q):
    """A library that says "too many requests" is left alone for the rest of the run."""
    name = item[0].__name__
    if name in DEAD:
        return []
    before = len(sv.ERRORS)
    found = _run_lib(item, q)
    if any('429' in e for e in sv.ERRORS[before:] if e.startswith(name)):
        DEAD.add(name)
    return found


def wide():
    return fx.W > fx.H


def set_format(name):
    vertical = str(name).lower() in ('vertical', 'portrait', '9:16', 'short')
    fx.W, fx.H = (1080, 1920) if vertical else (1920, 1080)
    fx.BW, fx.BH = fx.W * 3 // 2, fx.H * 3 // 2
    lib.ORIENT = 'portrait' if vertical else 'landscape'


def small_thumb(c):
    from PIL import Image
    t = sv.thumbnail(c)
    if not t:
        return None
    try:
        im = Image.open(io.BytesIO(t[0])).convert('RGB')
        im.thumbnail((448, 448))
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=80)
        return base64.b64encode(buf.getvalue()).decode()
    except Exception:  # noqa
        return None


def rank(line, wanted, cands, audience, focus_on=''):
    """Score every candidate and return those that really fit, highest first."""
    parts, kept = [], []
    for c in cands:
        data = small_thumb(c)
        if data:
            parts += [{'text': 'Candidate %d:' % len(kept)}, {'inlineData': {'mimeType': 'image/jpeg', 'data': data}}]
            kept.append(c)
    if not kept:
        return []
    ask = ('Choose footage for one line of a video.\nLine: ' + line + '\nWanted picture: ' + wanted + '\nAudience: ' + audience +
           '\nScore EVERY candidate 0-10. 9-10: exactly the wanted subject, action and mood. 6-8: clearly shows the idea. '
           '0-5: generic, only loosely related, blurry or full of text. A recognisable reaction moment that lands the joke counts as '
           'exact. Always 0-5, however good it looks: a screenshot or preview of a website or app (buttons, arrows, thumbnails); '
           'printed text that contradicts the line, such as a different year; a time of day or place that contradicts the line '
           '(daylight for a night line); music video, concert or film trailer footage of performers (a short reaction meme is '
           'fine). Set watermark true if a stock-site name or logo is printed across the picture. Also give the point to frame as x,y between '
           '0 and 1: the centre of ' + (focus_on or 'the main subject or face') +
           '. Reply as JSON {"scores": [{"i": 0, "score": 7, "watermark": false, "focus": [0.5, 0.4]}]}')
    try:
        j = sv.gemini_call(sv.VISION_MODELS, {'contents': [{'parts': [{'text': ask}] + parts}],
                                              'generationConfig': {'responseMimeType': 'application/json'}})
        rows = []
        for b in sv.gemini.extract_json(sv.gemini.response_text(j))['scores']:
            i, score = int(b['i']), float(b['score'])
            if 0 <= i < len(kept) and score >= MIN_SCORE and not b.get('watermark'):
                f = b.get('focus') or [0.5, 0.5]
                rows.append((score, i, [min(1.0, max(0.0, float(f[0]))), min(1.0, max(0.0, float(f[1])))]))
        rows.sort(key=lambda r: -r[0])
        if rows:
            SCORES.append('- %s: best %.0f/10 (%s), %d options compared' % (wanted[:60], rows[0][0], kept[rows[0][1]]['provider'], len(kept)))
        return [dict(kept[i], focus=f) for _, i, f in rows]
    except Exception as e:  # noqa
        sv.note('vision check (web clips skipped, they cannot be checked for watermarks)', e)
        return [c for c in kept if c['provider'] not in sv.web.SITES or c['provider'] == 'tenor_web']


def words_screen(scene):
    """Huge words, one short phrase at a time as it is spoken, on a plain patterned background."""
    phrases = scene.get('words')
    if not phrases:
        w = scene['narration'].split()
        phrases = [' '.join(w[i:i + 2]) for i in range(0, len(w), 2)]
    scene['layers'] = [{'kind': 'text', 'style': 'big', 'text': '\\N'.join(p.split()), 'on': p.split()[0], 'dur': 60,
                        'pos': 'center'} for p in phrases]
    scene['layers'][0]['on'] = ''


def find_assets(scene, genre, audience, skip, want):
    typ = str(scene.get('type') or 'auto').lower()
    if typ == 'words':
        words_screen(scene)
        return []
    kinds = sv.KINDS.get(typ, ['video', 'photo'])
    if not kinds:
        return []
    if genre == 'history' and 'art' not in kinds:
        kinds = kinds + ['art']
    if typ == 'auto' and genre in ('comedy', 'roast', 'compilation'):
        kinds = ['meme', 'video']  # reaction clips first, like the examples
    queries = scene.get('search') or []
    queries = [queries] if isinstance(queries, str) else queries
    wanted = str(scene.get('visual') or ', '.join(queries))
    for kset, source in ((kinds, scene.get('source')), (['video', 'photo', 'meme'], None)):
        pool = {}
        for q in queries[:3]:
            for c in sv.search(q, kset, skip, source)[:7]:
                pool.setdefault(c['url'], c)
        picks = rank(scene['narration'], wanted, list(pool.values())[:20], audience, scene.get('focus_on', ''))
        if picks:
            return picks
    sv.note('scene', 'nothing relevant found, showing words instead: ' + wanted)
    words_screen(scene)
    return []


def font(text, size):
    from PIL import ImageFont
    family = 'Noto Sans Devanagari' if any('\u0900' <= ch <= '\u097f' for ch in text) else 'Noto Sans'
    path = subprocess.run(['fc-match', '-f', '%{file}', family + ':bold'], capture_output=True, text=True, check=True).stdout
    return ImageFont.truetype(path, size)


def card(l):
    """A headline card: optional label bar, bold title, optional picture."""
    from PIL import Image, ImageDraw, ImageOps
    title, label = str(l.get('title', '')), str(l.get('label', ''))
    f = font(title, 84)
    probe = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    lines, cur = [], ''
    for w in title.split():
        trial = (cur + ' ' + w).strip()
        if cur and probe.textlength(trial, font=f) > 900:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    picture = None
    if l.get('search'):
        found = layer_asset({'kind': 'image', 'search': l['search']}, title, 'any viewers')
        if found:
            try:
                picture = ImageOps.fit(Image.open(found[0]).convert('RGB'), (920, 520))
            except Exception as e:  # noqa
                sv.note('card picture', e)
    top = 100 if label else 40
    height = top + 112 * len(lines) + (560 if picture else 0) + 40
    im = Image.new('RGBA', (1000, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 999, height - 1), 36, fill=(255, 255, 255, 255))
    if label:
        d.rounded_rectangle((40, 30, 60 + probe.textlength(label, font=font(label, 44)) + 20, 92), 10, fill=(200, 20, 30, 255))
        d.text((60, 34), label, font=font(label, 44), fill=(255, 255, 255, 255))
    for i, line in enumerate(lines):
        d.text((40, top + 112 * i), line, font=f, fill=(15, 15, 15, 255))
    if picture:
        im.paste(picture, (40, top + 112 * len(lines) + 20))
    sv.download.n += 1
    path = sv.TMP / ('card_%03d.png' % sv.download.n)
    im.save(path)
    return path


def title_bar(l):
    """Numbered heading along the bottom, as in "01 | OLD MAN STEVE WAS A MISTAKE"."""
    from PIL import Image, ImageDraw
    number, title = str(l.get('number', '')), str(l.get('text', '')).upper()
    size = 64
    probe = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    while size > 30 and probe.textlength(title, font=font(title, size)) > 1180:
        size -= 4
    left = 170 if number else 0
    wide_bar = left + int(probe.textlength(title, font=font(title, size))) + 60
    im = Image.new('RGBA', (wide_bar, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if number:
        d.rectangle((0, 0, 169, 129), fill=(255, 255, 255, 255))
        d.text((85, 65), number, font=font(number, 76), fill=(15, 15, 15, 255), anchor='mm')
    d.rectangle((left, 0, wide_bar - 1, 129), fill=(190, 208, 75, 255))
    d.text((left + 30, 65), title, font=font(title, size), fill=(15, 15, 15, 255), anchor='lm')
    return save_png(im, 'title')


def save_png(im, name):
    sv.download.n += 1
    path = sv.TMP / ('%s_%03d.png' % (name, sv.download.n))
    im.save(path)
    return path


def circle_crop(path):
    from PIL import Image, ImageDraw, ImageOps
    im = ImageOps.fit(Image.open(path).convert('RGBA'), (600, 600))
    mask = Image.new('L', (600, 600), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 599, 599), fill=255)
    im.putalpha(mask)
    ImageDraw.Draw(im).ellipse((5, 5, 594, 594), outline=(255, 255, 255, 255), width=12)
    return save_png(im, 'sticker')


CARD = {'provider': 'card', 'credit': '', 'page': ''}
_layer_asset = sv.layer_asset


def layer_asset(l, line, audience):
    kind = l.get('kind')
    if kind == 'card':
        l.setdefault('size', 0.44 if wide() else 0.86)
        l.setdefault('anim', 'slide')
        l.setdefault('pos', 'bl' if wide() else 'bottom')
        return card(l), 'pip', None, CARD
    if kind == 'title':
        from PIL import Image
        bar = title_bar(l)
        share = 0.72 if wide() else 0.94
        l.setdefault('size', share * min(1.0, Image.open(bar).width / 1300))
        l.setdefault('anim', 'slide')
        l.setdefault('pos', 'lower')
        return bar, 'pip', None, CARD
    if kind == 'model':
        l.setdefault('size', 0.36 if wide() else 0.6)
        l.setdefault('anim', 'none')
        l.setdefault('pos', 'center')
        q = str(l.get('search') or '')
        found = stock_3d.search(q)
        for c in (rank(line, q, found, audience) or found)[:3]:
            try:
                sv.download.n += 1
                out = stock_3d.render(c, sv.TMP / ('model_%03d.mov' % sv.download.n))
                return out, 'pip', None, c
            except Exception as e:  # noqa
                sv.note('3D model ' + c['provider'], e)
        sv.note('model', 'nothing found for ' + q)
        return None
    if kind == 'sticker':
        l.setdefault('size', 0.17 if wide() else 0.3)
        l.setdefault('pos', 'tr')
        found = _layer_asset(dict(l, kind='image'), line, audience)
        return (circle_crop(found[0]), 'pip', None, found[3]) if found else None
    if wide():
        l.setdefault('size', 0.34)
    if kind in ('greenscreen', 'overlay'):
        q = str(l.get('search') or '')
        phrase = q + (' green screen' if kind == 'greenscreen' else ' black background')
        found = sv.search(phrase, ['video'], set(), l.get('source')) + sv.search(phrase, ['archive'], set())
        vids = list({c['url']: c for c in found if c['kind'] == 'video'}.values())[:12]
        for c in rank(line, phrase, vids, audience)[:5]:
            path = sv.download(c)
            if not path:
                continue
            r, g, b = fx.corner_colour(path)
            if kind == 'greenscreen' and g > 90 and g > r * 1.35 and g > b * 1.35:
                return path, 'key', (r, g, b), c
            if kind == 'overlay' and max(r, g, b) < 45:
                return path, 'screen', None, c
        sv.note(kind, 'no fitting clip for: ' + q)
        return None
    return _layer_asset(l, line, audience)


def text_event(l, t0, t1, focus):
    cx, cy = fx.POS.get(l.get('pos'), (.5, .3))
    body = str(l.get('text', '')).replace('\n', '\\N')
    pop = '\\fscx40\\fscy40\\t(0,140,\\fscx100\\fscy100)'
    return 'Dialogue: 1,%s,%s,%s,{\\an5\\blur1.2\\pos(%d,%d)%s}%s' % (
        sv.ts(t0), sv.ts(t1), l.get('style') or 't', int(cx * fx.W), int(cy * fx.H), pop, body)


_graphic = sv.graphic


def graphic(l, t0, t1, focus):
    """A text layer with 'symbol' pops that symbol around the subject, one after another."""
    if l['kind'] != 'text':
        return _graphic(l, t0, t1, focus)
    if not l.get('symbol'):
        return text_event(l, t0, t1, focus)
    out = []
    spots = [(-.22, -.18), (.21, -.22), (-.3, .08), (.28, .04), (-.09, -.3), (.14, .2)]
    for i, (dx, dy) in enumerate(spots):
        fx.POS['s%d' % i] = (min(.92, max(.08, focus[0] + dx)), min(.88, max(.12, focus[1] + dy)))
        at = min(t0 + i * 0.12, t1 - 0.1)
        out.append(text_event({'text': l['symbol'], 'pos': 's%d' % i, 'style': 'q'}, at, t1, focus))
    return '\n'.join(out)


def seconds(stamp):
    h, m, sec = stamp.split(':')
    return int(h) * 3600 + int(m) * 60 + float(sec)


def subtitles(words, extra, path, show_captions):
    rows = [r for e in extra for r in e.split('\n')]
    cut = [r.split(',', 4) for r in rows]
    big = sorted((c for c in cut if c[3] == 'big'), key=lambda c: seconds(c[1]))
    for now, later in zip(big, big[1:]):
        if seconds(later[1]) < seconds(now[2]):
            now[2] = later[1]  # the next phrase replaces this one
    rows = [','.join(c) for c in cut]
    size = fx.W if not wide() else fx.H
    head = ('[Script Info]\nPlayResX: %d\nPlayResY: %d\n\n[V4+ Styles]\n'
            'Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\n'
            'Style: c,Noto Sans Devanagari,%d,&H00FFFFFF,&H00000000,1,1,6,2,2,80,80,%d\n'
            'Style: t,Noto Sans Devanagari,%d,&H0000E6FF,&H00000000,1,1,12,4,5,60,60,0\n'
            'Style: big,Noto Sans Devanagari,%d,&H00FFFFFF,&H00505050,1,1,6,6,5,40,40,0\n'
            'Style: q,Noto Sans Devanagari,%d,&H00FFFFFF,&H00000000,1,1,8,4,5,0,0,0\n'
            'Style: g,Noto Sans Devanagari,80,&H0000FFFF,&H00000000,1,1,6,0,5,0,0,0\n\n[Events]\n'
            'Format: Layer,Start,End,Style,Text\n') % (
        fx.W, fx.H, size * 8 // 100, fx.H * 6 // 100 if wide() else 430, size * 18 // 100, size * 30 // 100, size * 26 // 100)
    if show_captions:
        group = []
        for w in words:
            group.append(w)
            if len(group) == 4 or w[0][-1] in '.?!\u0964' or w is words[-1]:
                rows.append('Dialogue: 0,%s,%s,c,%s' % (sv.ts(group[0][1]), sv.ts(group[-1][2] + 0.1), ' '.join(x[0] for x in group)))
                group = []
    path.write_text(head + '\n'.join(rows) + '\n', encoding='utf-8')


def backdrop():
    from PIL import Image, ImageDraw
    w, h = fx.W, fx.H
    path = sv.TMP / ('backdrop_%d.png' % w)
    if not path.exists():
        im = Image.new('RGB', (w, h), (17, 17, 20))
        d = ImageDraw.Draw(im)
        for row in range(-100, h + 180, 70):
            d.line([(x, row + 45 * math.sin(x / 130 + row / 190) + 25 * math.sin(x / 47)) for x in range(0, w + 24, 12)],
                   fill=(40, 40, 46), width=3)
        im.save(path)
    return path


def tv_frame():
    """A television on the patterned background with a clear hole for the screen. Returns (png, x, y, w, h)."""
    from PIL import Image, ImageDraw
    w, h = fx.W, fx.H
    sw, sh = (w * 56 // 100, h * 66 // 100) if wide() else (w * 80 // 100, h * 46 // 100)
    sw, sh = sw // 2 * 2, sh // 2 * 2
    x, y = (w - sw) // 2, (h - sh) // 2 - h // 40
    path = sv.TMP / ('tv_%d.png' % w)
    if not path.exists():
        im = Image.open(backdrop()).convert('RGBA')
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((x - 60, y - 60, x + sw + 60, y + sh + 110), 50, fill=(28, 26, 26, 255), outline=(90, 80, 70, 255), width=8)
        for i in range(3):
            cx = x + sw - 60 - i * 80
            d.ellipse((cx - 22, y + sh + 35, cx + 22, y + sh + 79), fill=(110, 100, 90, 255))
        d.rounded_rectangle((x - 14, y - 14, x + sw + 14, y + sh + 14), 44, fill=(8, 8, 8, 255))
        d.rounded_rectangle((x, y, x + sw, y + sh), 34, fill=(0, 0, 0, 0))
        im.save(path)
    return path, x, y, sw, sh


_shot = fx.shot


def shot(src, kind, frames, out, move='slow_in', focus=(.5, .5), hit=0.3, looks=(), transition='cut'):
    if src is None:
        src, kind = backdrop(), 'photo'
        move = 'slow_in'
    if 'tv' not in looks:
        return _shot(src, kind, frames, out, move, focus, hit, looks, transition)
    inner = str(out) + '.inner.mp4'
    _shot(src, kind, frames, inner, move, focus, hit, [n for n in looks if n != 'tv'], 'cut')
    png, x, y, sw, sh = tv_frame()
    graph = (f'[0:v]scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},pad={fx.W}:{fx.H}:{x}:{y}[s];'
             f'[s][1:v]overlay=0:0')
    if fx.TRANSITIONS.get(transition):
        graph += ',' + fx.TRANSITIONS[transition]
    fx.ff('-i', inner, '-loop', 1, '-framerate', fx.FPS, '-i', png, '-filter_complex', graph + ',format=yuv420p',
          '-frames:v', frames, *fx.ENC, out)


_make = sv.make


def make(pkg, report):
    pkg['bgm'] = False  # never background music; only the sound effects a scene asks for
    pkg.pop('music', None)
    pkg.setdefault('captions', False)
    set_format(pkg.get('format', 'landscape'))
    for s in pkg['scenes']:
        if s.get('frame') == 'tv':
            s['look'] = list(s.get('look') or []) + ['tv']
        pictures, keep = 0, []
        for l in s.get('layers') or []:
            if l.get('kind') not in ('text', 'arrow', 'circle', 'title'):
                pictures += 1
                if pictures > 1:
                    sv.note('layers', 'only one picture layer per scene, dropped ' + str(l.get('kind')))
                    continue
            keep.append(l)
        s['layers'] = keep
    _make(pkg, report)
    report += ['', 'Footage scores:'] + SCORES


fx.POS['lower'] = (.5, .86)
sv.run_lib, sv.rank, sv.find_assets, sv.layer_asset = run_lib, rank, find_assets, layer_asset
sv.graphic, sv.subtitles, sv.make, fx.shot = graphic, subtitles, make, shot

if __name__ == '__main__':
    sv.main()
