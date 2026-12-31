"""House style on top of stock_video.py: no BGM, no glitch, footage chosen by score, few and meaningful layers.
Run: python pipeline/stock_director.py jobs/stock.json"""
import base64
import io
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_video as sv  # noqa: E402

fx, lib = sv.fx, sv.lib
SCORES = []
MIN_SCORE = 6

# calm defaults: hard cuts, slow moves, no automatic looks; effects only when a scene asks
for g, v in list(sv.GENRES.items()):
    sv.GENRES[g] = ([], ['slow_in', 'slow_out'], 'cut', v[3])
for table in (fx.LOOKS, fx.TRANSITIONS, fx.SOUNDS):
    table.pop('glitch', None)
for i in range(6):
    fx.POS['w%d' % i] = (.5, .27 + .095 * i)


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
           '0-5: generic, only loosely related, watermarked, blurry or full of text. Also give the point to frame as x,y between '
           '0 and 1: the centre of ' + (focus_on or 'the main subject or face') +
           '. Reply as JSON {"scores": [{"i": 0, "score": 7, "focus": [0.5, 0.4]}]}')
    try:
        j = sv.gemini_call(sv.VISION_MODELS, {'contents': [{'parts': [{'text': ask}] + parts}],
                                              'generationConfig': {'responseMimeType': 'application/json'}})
        rows = []
        for b in sv.gemini.extract_json(sv.gemini.response_text(j))['scores']:
            i, score = int(b['i']), float(b['score'])
            if 0 <= i < len(kept) and score >= MIN_SCORE:
                f = b.get('focus') or [0.5, 0.5]
                rows.append((score, i, [min(1.0, max(0.0, float(f[0]))), min(1.0, max(0.0, float(f[1])))]))
        rows.sort(key=lambda r: -r[0])
        if rows:
            SCORES.append('- %s: best %.0f/10 (%s), %d options compared' % (wanted[:60], rows[0][0], kept[rows[0][1]]['provider'], len(kept)))
        return [dict(kept[i], focus=f) for _, i, f in rows]
    except Exception as e:  # noqa
        sv.note('vision check (assets used unchecked)', e)
        return kept


def words_screen(scene):
    """Big words appearing as they are spoken, on a plain patterned background."""
    phrases = scene.get('words')
    if not phrases:
        w = scene['narration'].split()
        step = max(1, math.ceil(len(w) / 5))
        phrases = [' '.join(w[i:i + step]) for i in range(0, len(w), step)]
    scene['layers'] = [{'kind': 'text', 'text': p, 'on': p.split()[0], 'dur': 60, 'pos': 'w%d' % i}
                       for i, p in enumerate(phrases[:6])]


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
    f = font(title, 66)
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
    height = top + 92 * len(lines) + (560 if picture else 0) + 40
    im = Image.new('RGBA', (1000, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 999, height - 1), 36, fill=(255, 255, 255, 255))
    if label:
        d.rounded_rectangle((40, 30, 60 + probe.textlength(label, font=font(label, 44)) + 20, 92), 10, fill=(200, 20, 30, 255))
        d.text((60, 34), label, font=font(label, 44), fill=(255, 255, 255, 255))
    for i, line in enumerate(lines):
        d.text((40, top + 92 * i), line, font=f, fill=(15, 15, 15, 255))
    if picture:
        im.paste(picture, (40, top + 92 * len(lines) + 20))
    sv.download.n += 1
    path = sv.TMP / ('card_%03d.png' % sv.download.n)
    im.save(path)
    return path


_layer_asset = sv.layer_asset


def layer_asset(l, line, audience):
    kind = l.get('kind')
    if kind == 'card':
        l.setdefault('size', 0.86)
        l.setdefault('anim', 'slide')
        l.setdefault('pos', 'bottom')
        return card(l), 'pip', None, {'provider': 'card', 'credit': '', 'page': ''}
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


_graphic = sv.graphic


def graphic(l, t0, t1, focus):
    """A text layer with 'symbol' pops that symbol around the subject, one after another."""
    if not l.get('symbol'):
        return _graphic(l, t0, t1, focus)
    out = []
    spots = [(-.28, -.14), (.27, -.17), (-.33, .05), (.31, .03), (-.12, -.23), (.16, .14)]
    for i, (dx, dy) in enumerate(spots):
        fx.POS['s%d' % i] = (min(.92, max(.08, focus[0] + dx)), min(.9, max(.08, focus[1] + dy)))
        at = min(t0 + i * 0.12, t1 - 0.1)
        out.append(_graphic({'kind': 'text', 'text': l['symbol'], 'pos': 's%d' % i}, at, t1, focus))
    return '\n'.join(out)


def backdrop():
    from PIL import Image, ImageDraw
    path = sv.TMP / 'backdrop.png'
    if not path.exists():
        im = Image.new('RGB', (1080, 1920), (17, 17, 20))
        d = ImageDraw.Draw(im)
        for row in range(-100, 2100, 70):
            d.line([(x, row + 45 * math.sin(x / 130 + row / 190) + 25 * math.sin(x / 47)) for x in range(0, 1100, 12)],
                   fill=(40, 40, 46), width=3)
        im.save(path)
    return path


_shot = fx.shot


def shot(src, kind, frames, out, *a, **k):
    if src is None:
        src, kind = backdrop(), 'photo'
    _shot(src, kind, frames, out, *a, **k)


_make = sv.make


def make(pkg, report):
    pkg['bgm'] = False  # never background music; only the sound effects a scene asks for
    pkg.pop('music', None)
    pkg.setdefault('captions', False)
    for s in pkg['scenes']:
        pictures, keep = 0, []
        for l in s.get('layers') or []:
            if l.get('kind') not in ('text', 'arrow', 'circle'):
                pictures += 1
                if pictures > 1:
                    sv.note('layers', 'only one picture layer per scene, dropped ' + str(l.get('kind')))
                    continue
            keep.append(l)
        s['layers'] = keep
    _make(pkg, report)
    report += ['', 'Footage scores:'] + SCORES


sv.rank, sv.find_assets, sv.layer_asset, sv.graphic, sv.make, fx.shot = rank, find_assets, layer_asset, graphic, make, shot

if __name__ == '__main__':
    sv.main()
