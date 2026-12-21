#!/usr/bin/env python3
"""Gemini PAID API grid images for Hindi Shorts (shorts.yml, shorts_batch.yml / run_batch.sh and gemini_check.yml).

The pictures are made by API requests to the Gemini paid API (generateContent, or batchGenerateContent in batch mode), model gemini-nano-banana-2.1. This is NOT the
Google Flow app. Only the secret GEMINI_PAID_API_KEY is used, and only for these pictures; the voiceover and everything else use the
free-tier GEMINI_API_KEY keys.

Package keys (jobs/package.json, jobs/batch/*.json or jobs/queue/*.json):
  "image_mode":   "gemini_paid"   (the package decides who makes the pictures: qwen, cloudflare, flow, flow_cloud or gemini_paid)
  "gemini_grid":  1 | 2 | 4 | 9 (also "2x2", "3x3", "1x2" = rows x columns)      default 9 (3x3)
  "gemini_ratio": any width:height like "1:1", "2:3", "3:5", "4:5"  of ONE final picture      default "4:5"
                  (the sheet is asked in the closest ratio the API supports to the whole grid: 3x3 panels of 4:5 = a 4:5 sheet;
                  the reel renderer also takes the shape of the picture window from this key, see pipeline/look_patch.py)
  "gemini_divider": thickness of the magenta divider lines in percent of the sheet width, 0.5 to 4      default 2 for sheets of up to 4 panels,
                  1 for bigger sheets (thin on purpose: the space is for the pictures, the slicer only needs a clear line)
  "gemini_size":  "1K" (default) | "2K" | "4K"      size of the whole SHEET asked from Gemini (keep 1K: the upscaler below restores the detail)
  "gemini_upscale": "2K" (default) | "1K" | "4K" | a number | "off"   long edge of every final picture; each sliced panel is enlarged with the
                  open-source Real-ESRGAN (pipeline/upscale.py, CPU). A problem there is a loud warning and plain Lanczos, never a lost reel.
  "gemini_mode":  "batch" (default: 50% price, up to 24 h) | "now" (same run)
  "gemini_model": default gemini-nano-banana-2.1
  "gemini_thinking": "minimal" (default) | "medium" | "high" | "default"      generationConfig.thinkingConfig.thinkingLevel sent with every request.
                  Hidden thinking tokens are billed as text output (about $3 per 1M), and gemini-nano-banana-2.1 thinks at "medium" when nothing is
                  sent, so "minimal" is the cheap setting. "default" sends nothing (the model's own default). "low" is not offered: this model does
                  not support it. If the API refuses the setting (HTTP 400 that mentions thinking), the same request is sent ONCE more without it,
                  with a loud warning (a refused request generates nothing).

Commands: detect <package.json> | peek <package.json> | run --package F --prompts F [--out DIR] [--prep DIR] [--origin standalone|batch]
          [--name NAME] | fetch <record> <dir> | check | flowmode (stdin -> stdout)
The only Gemini secret read here is GEMINI_PAID_API_KEY.
The voice and word timing are made ONCE: in batch mode the run saves them on Drive (record/prep) and the render run takes them from there.
A failed sheet is retried ONCE; after that the run fails loudly. Nothing falls back to a full-price call.

RUN REPORT (pipeline/gemini_report.py): every API request is logged with its tokens, time and estimated cost; at the end of a "now" run the
report (report.txt, report.json, the exact sheet prompts and the sheets as returned) is written to <out>/report and uploaded as the artifact
gemini-paid-api-report; the short version goes to the run summary page.
"""
import base64, datetime, io, json, math, os, re, subprocess, sys, tempfile, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

API = 'https://generativelanguage.googleapis.com/v1beta'
MODEL = 'gemini-nano-banana-2.1'
SUPPORTED = ['1:1', '3:2', '2:3', '3:4', '1:4', '4:1', '4:3', '4:5', '5:4', '1:8', '8:1', '9:16', '16:9', '21:9', '9:21']
LAYOUT = {1: (1, 1), 2: (1, 2), 4: (2, 2), 9: (3, 3)}
MODE_NAMES = {'gemini_paid', 'gemini', 'geminipaid', 'gemini_grid', 'paid_gemini'}
THINKING = ('minimal', 'medium', 'high')   # levels this image model accepts (LOW is not supported by gemini-nano-banana-2.1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini_report as GR
EXPIRE_H = 49
CALLS = 0
FAILED = []


class Fail(Exception):
    pass


class ApiError(Exception):
    def __init__(self, code, body):
        super().__init__('HTTP %s: %s' % (code, body))
        self.code = code


def say(*a):
    print(' '.join(str(x) for x in a) + '\n', end='', flush=True)   # one write per line, so lines of parallel sheets never mix


def die(msg):
    say('::error::GEMINI PAID API: ' + msg)
    sys.exit(1)


def out(k, v):
    p = os.environ.get('GITHUB_OUTPUT')
    if p:
        with open(p, 'a') as f:
            f.write('%s=%s\n' % (k, v))


def norm_mode(v):
    return re.sub(r'[\s-]+', '_', str(v or '').strip().lower())


def think_of(v):
    """gemini_thinking -> 'minimal' | 'medium' | 'high', or None for 'default' (nothing is sent, the model decides). Missing = 'minimal'."""
    v = str(v or 'minimal').strip().lower()
    if v in ('default', 'none'):
        return None
    if v not in THINKING:
        die('gemini_thinking "%s" must be minimal, medium, high or default (low is not supported by this image model)' % v)
    return v


def settings(pkg):
    g = pkg.get('gemini_grid', 9)
    m = re.match(r'^\s*(\d)\s*[x\u00d7]\s*(\d)\s*$', str(g))
    if m:
        rows, cols = int(m.group(1)), int(m.group(2))
    else:
        try:
            rows, cols = LAYOUT[int(g)]
        except Exception:
            die('gemini_grid "%s" must be 1, 2, 4, 9 or rows x columns like 2x2' % g)
    if not (1 <= rows <= 4 and 1 <= cols <= 4):
        die('gemini_grid "%s": rows and columns must be 1 to 4' % g)
    m = re.match(r'^\s*(\d+)\s*:\s*(\d+)\s*$', str(pkg.get('gemini_ratio') or '4:5'))
    if not m:
        die('gemini_ratio must look like 2:3 (width:height)')
    w, h = int(m.group(1)), int(m.group(2))
    size = str(pkg.get('gemini_size') or '1K').upper()
    if size not in ('1K', '2K', '4K'):
        die('gemini_size must be 1K, 2K or 4K')
    mode = str(pkg.get('gemini_mode') or 'batch').lower()
    if mode not in ('batch', 'now'):
        die('gemini_mode must be batch or now')
    model = str(pkg.get('gemini_model') or os.environ.get('GEMINI_MODEL') or MODEL)
    try:
        gutter = float(pkg.get('gemini_divider') or (2.0 if rows * cols <= 4 else 1.0))
    except (TypeError, ValueError):
        die('gemini_divider must be a number (percent of the sheet width), for example 1')
    if not 0.5 <= gutter <= 4:
        die('gemini_divider must be between 0.5 and 4 (percent of the sheet width)')
    think = think_of(pkg.get('gemini_thinking'))
    try:
        import upscale
        up = upscale.target_of(pkg.get('gemini_upscale', '2K'))
    except ValueError as e:
        die(str(e))
    return dict(rows=rows, cols=cols, w=w, h=h, size=size, mode=mode, model=model, upscale=up, gutter=gutter, thinking=think)


def sheet_ratio(s):
    want = (s['cols'] * s['w']) / float(s['rows'] * s['h'])

    def val(r):
        a, b = r.split(':')
        return int(a) / float(b)
    return min(SUPPORTED, key=lambda r: abs(math.log(val(r) / want)))


def shape_of(w, h):
    """'portrait' (taller than wide), 'landscape' (wider than tall) or 'square' (within 2%) for a width:height."""
    v = w / float(h)
    return 'square' if abs(v - 1) < 0.02 else ('portrait' if v < 1 else 'landscape')


def ratio_text(ratio):
    """'portrait 2:3' for an API aspect ratio string like '2:3'."""
    a, b = (int(x) for x in ratio.split(':'))
    return '%s %s' % (shape_of(a, b), ratio)


def layout_text(s, ratio):
    """One plain sentence: which sheet shape is asked from the API and which panel shape it is cut into."""
    return 'SHEET shape = %s (aspectRatio %s sent to the API), grid %dx%d, each PANEL = %s %d:%d' % (
        shape_of(*[int(x) for x in ratio.split(':')]), ratio, s['rows'], s['cols'], shape_of(s['w'], s['h']), s['w'], s['h'])


GUTTER = (255, 0, 255)   # flat magenta divider colour: never part of the art, so the slicer can find the cut lines exactly


def fit_shape_words(texts, s):
    """The ONE ART STYLE sentence of a package says 'square frame'. When the panels are not square, those words are changed to the real shape,
    so the model does not compose a square picture inside a 4:5 panel. Only the phrases 'square frame' and 'square 1:1' are touched (a scene
    that says 'a square window' keeps it). Returns (texts, how many scene texts were changed)."""
    w, h = s['w'], s['h']
    if shape_of(w, h) == 'square':
        return texts, 0
    shape = '%d:%d %s frame' % (w, h, shape_of(w, h))
    plain = '%d:%d' % (w, h)
    outl, n = [], 0
    for t in texts:
        u = re.sub(r'(?i)\bsquare frame\b', lambda m: shape, t)
        u = re.sub(r'(?i)\bsquare 1:1\b', lambda m: plain, u)
        n += 1 if u != t else 0
        outl.append(u)
    return outl, n


def sheet_prompt(texts, s):
    rows, cols = s['rows'], s['cols']
    cells = rows * cols
    if cells == 1:
        return texts[0].strip()
    gut = s.get('gutter') or (2.0 if cells <= 4 else 1.0)   # records saved before this setting existed get the old 2% for 2x2
    head = (
        'Create ONE single image that is a precise contact sheet of %d row(s) x %d column(s) = %d panels. '
        'LAYOUT RULES (very important, the image is cut apart by a program afterwards): '
        '(1) All %d panels are exactly the same size and have the proportions %d:%d (width:height). '
        '(2) The panels are separated by straight, THIN dividers of FLAT PURE MAGENTA (RGB 255,0,255), each only about %s%% of the image width wide '
        '(no thicker, so the panels keep almost the whole sheet), but always solid, clearly visible and unbroken, '
        'perfectly horizontal or perfectly vertical, the same width everywhere, with no gradient, no shadow and no texture. '
        'The magenta appears ONLY in these dividers, never inside a panel. '
        '(3) The outer edge of the image has NO border and no margin: the outer panels run right to the image edge. '
        '(4) Every panel is its own complete, full-frame picture that fills its panel edge to edge, drawn in exactly the same art style, '
        'with the same characters, the same faces and the same colour palette in every panel. Nothing from one panel crosses into another panel or touches a divider: '
        'keep every subject and its limbs, objects and shadows well inside its own panel with a small safe margin. '
        '(5) No text, captions, numbers, frames, rounded corners, borders or watermarks anywhere. '
        'Reading order is left to right, then top to bottom.' % (rows, cols, cells, cells, s['w'], s['h'], '%g' % gut))
    parts = []
    for i in range(cells):
        r, c = divmod(i, cols)
        tag = 'PANEL %d (row %d, column %d)' % (i + 1, r + 1, c + 1)
        if i < len(texts):
            parts.append('%s:\n%s' % (tag, texts[i].strip()))
        else:
            parts.append('%s: fill this panel with one flat mid-grey colour and nothing else.' % tag)
    return head + '\n\n' + '\n\n'.join(parts)


def req_body(prompt, ratio, size, thinking=None):
    """One generateContent / batch request body. thinking = 'minimal' | 'medium' | 'high' adds generationConfig.thinkingConfig.thinkingLevel
    (thoughts are not asked back, so includeThoughts is not set); None sends no thinkingConfig (the model's own default)."""
    cfg = {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': ratio, 'imageSize': size}}
    if thinking:
        cfg['thinkingConfig'] = {'thinkingLevel': thinking}
    return {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}], 'generationConfig': cfg}


def think_refused(x, think):
    """True when the API answered HTTP 400 and the message mentions thinking, while a thinking level was sent."""
    return bool(think) and getattr(x, 'code', 0) == 400 and 'think' in str(x).lower()


def generate(s, prompt, ratio, label):
    """One generateContent request with the thinking level of the settings. If the API refuses the thinking setting (HTTP 400 that mentions it),
    the same request is sent ONCE more without it, with a loud warning: a request refused for its settings generates nothing, so nothing is
    billed twice. Any other error is raised as before."""
    url = '%s/models/%s:generateContent' % (API, s['model'])
    think = s.get('thinking')
    try:
        return api('POST', url, req_body(prompt, ratio, s['size'], think))
    except ApiError as x:
        if not think_refused(x, think):
            raise
        say('::warning::GEMINI PAID API: %s: the API refused thinkingLevel "%s" (%s). Sending the same request again WITHOUT it, so the model '
            'thinks at its own default level (costs a little more). Fix or remove "gemini_thinking" in the package.' % (label, think, str(x)[:200]))
        return api('POST', url, req_body(prompt, ratio, s['size'], None))


def image_from(resp):
    for c in (resp or {}).get('candidates') or []:
        for p in ((c.get('content') or {}).get('parts')) or []:
            d = p.get('inlineData') or p.get('inline_data')
            if d and d.get('data') and not p.get('thought'):
                return base64.b64decode(d['data'])
    return None


def why_none(resp):
    pf = (resp or {}).get('promptFeedback') or {}
    if pf.get('blockReason'):
        return 'blocked: %s' % pf['blockReason']
    for c in (resp or {}).get('candidates') or []:
        if c.get('finishReason') and c['finishReason'] != 'STOP':
            return 'finish reason: %s' % c['finishReason']
    return 'no image in the answer'


def api(method, url, body=None, timeout=300):
    key = os.environ.get('GEMINI_PAID_API_KEY', '').strip()
    if not key:
        die('secret GEMINI_PAID_API_KEY is not set (repo Settings > Secrets and variables > Actions)')
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={'x-goog-api-key': key, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise ApiError(e.code, e.read().decode('utf-8', 'replace')[:600])
    except Exception as e:
        raise ApiError(0, str(e)[:300])


def max_sheets():
    return int(os.environ.get('GEMINI_MAX_SHEETS') or 40)


def count_calls(n):
    global CALLS
    CALLS += n
    cap = max_sheets()
    if CALLS > cap:
        die('spending cap reached: %d sheets in this run, the limit is %d (GEMINI_MAX_SHEETS). Nothing more was sent.' % (CALLS, cap))


def _gutter_runs(im, axis):
    """Runs (start, end) of pixel columns (axis 'x') or rows (axis 'y') that are mostly magenta divider colour."""
    from PIL import Image, ImageChops
    r, g, b = im.split()
    mask = ImageChops.darker(ImageChops.darker(r.point(lambda v: 255 if v > 170 else 0), b.point(lambda v: 255 if v > 170 else 0)),
                             g.point(lambda v: 255 if v < 120 else 0))
    W, H = im.size
    prof = mask.resize((W, 1), Image.BOX) if axis == 'x' else mask.resize((1, H), Image.BOX)
    vals = list(prof.tobytes())
    runs, start = [], None
    for i, v in enumerate(vals):
        if v > 200 and start is None:
            start = i
        elif v <= 200 and start is not None:
            runs.append((start, i))
            start = None
    if start is not None:
        runs.append((start, len(vals)))
    return [r for r in runs if r[1] - r[0] >= max(2, len(vals) // 400)]


def _edges(im, axis, n):
    """[(start, end)] of the n panels along one axis. Cut along the divider lines the model drew (found by colour, checked against the
    expected place); when they are not clearly there, fall back to equal parts. Returns (edges, how)."""
    size = im.size[0] if axis == 'x' else im.size[1]
    equal = [(round(i * size / n), round((i + 1) * size / n)) for i in range(n)]
    if n == 1:
        return equal, 'single'
    runs = _gutter_runs(im, axis)
    cuts = []
    for k in range(1, n):
        want = k * size / n
        near = [r for r in runs if abs((r[0] + r[1]) / 2.0 - want) <= 0.3 * size / n]
        if not near:
            return equal, 'equal (divider %d not found)' % k
        cuts.append(min(near, key=lambda r: abs((r[0] + r[1]) / 2.0 - want)))
    edges, prev = [], 0
    for c in cuts:
        edges.append((prev, c[0]))
        prev = c[1]
    edges.append((prev, size))
    widths = [b - a for a, b in edges]
    if min(widths) < 0.7 * (size / n) or max(widths) > 1.3 * (size / n):
        return equal, 'equal (dividers look wrong)'
    return edges, 'dividers'


def slice_sheet(data, s, n, sheet_no=None, scenes=None, info=None, dbg=None):
    """Cuts the sheet into the n panels, each trimmed to the wanted ratio (gemini_ratio) around its centre, whatever the ratio is, and
    enlarged to the wanted size (gemini_upscale) with the open-source Real-ESRGAN (pipeline/upscale.py). sheet_no / scenes only name the
    pictures in the log; info (a dict) is filled with what the slicer did, for the run report. dbg = the report folder: every panel is saved
    there before the upscaler (panels_before_upscale/) and after it (upscaled/)."""
    from PIL import Image, ImageStat
    im = Image.open(io.BytesIO(data)).convert('RGB')
    W, H = im.size
    if info is not None:
        info['sheet_px'] = [W, H]
    if W < 256 or H < 256:
        raise Fail('sheet too small (%dx%d)' % (W, H))
    rows, cols = s['rows'], s['cols']
    xs, how_x = _edges(im, 'x', cols)
    ys, how_y = _edges(im, 'y', rows)
    asked = sheet_ratio(s)
    got_shape, asked_shape = shape_of(W, H), shape_of(*[int(x) for x in asked.split(':')])
    a, b = (int(x) for x in asked.split(':'))
    match = abs(math.log((W / float(H)) / (a / float(b)))) < 0.03
    say('Gemini paid API slicer%s: sheet came back %dx%d = %s sheet (asked %s, %s), columns cut by %s, rows cut by %s; panels cut to %s %d:%d' % (
        (' (sheet %d)' % sheet_no) if sheet_no else '', W, H, got_shape, ratio_text(asked), 'shape matches' if match else
        'WARNING: returned shape differs from the asked one', how_x, how_y, shape_of(s['w'], s['h']), s['w'], s['h']))
    if info is not None:
        info.update(how_x=how_x, how_y=how_y, panel_px=[], sheet_shape=got_shape, asked_shape=asked_shape, asked_ratio=asked, shape_match=match)
    target = s['w'] / float(s['h'])
    panels = []
    for i in range(n):
        r, c = divmod(i, cols)
        x0, x1 = xs[c]
        y0, y1 = ys[r]
        found = how_x == 'dividers' or how_y == 'dividers'
        ix, iy = round((x1 - x0) * (0.008 if found else 0.012)), round((y1 - y0) * (0.008 if found else 0.012))
        p = im.crop((x0 + ix, y0 + iy, x1 - ix, y1 - iy))
        pw, ph = p.size
        if pw / float(ph) > target:
            nw = round(ph * target)
            left = (pw - nw) // 2
            p = p.crop((left, 0, left + nw, ph))
        else:
            nh = round(pw / target)
            top = (ph - nh) // 2
            p = p.crop((0, top, pw, top + nh))
        if max(ImageStat.Stat(p.convert('L')).stddev) < 4:
            raise Fail('panel %d is blank' % (i + 1))
        px = p.resize((32, 32)).tobytes()
        mg = sum(1 for k in range(0, len(px), 3) if px[k] > 200 and px[k + 2] > 200 and px[k + 1] < 90)
        if mg > 40:
            raise Fail('panel %d still contains divider colour (the cut is off)' % (i + 1))
        if info is not None:
            info['panel_px'].append([p.width, p.height])
        save_dbg_panel(p, dbg, 'panels_before_upscale', scenes[i] if scenes and i < len(scenes) else i + 1, 'png')
        panels.append(p)
    up = s.get('upscale', 2048)   # records saved before this setting existed get the default
    if up:
        import upscale
        names = scenes or list(range(1, n + 1))
        panels = [upscale.upscale(p, up, tag='sheet %s panel %d -> scene %d' % (sheet_no or '?', k + 1, names[k] if k < len(names) else k + 1))
                  for k, p in enumerate(panels)]
        for k, p in enumerate(panels):
            save_dbg_panel(p, dbg, 'upscaled', names[k] if k < len(names) else k + 1, 'jpg')
    return panels


def load_prompts(pkg, path):
    items = None
    if path and os.path.isfile(path):
        try:
            d = json.load(open(path, encoding='utf-8'))
            if isinstance(d, dict):
                for k in ('prompts', 'scenes', 'items'):
                    if isinstance(d.get(k), list):
                        d = d[k]
                        break
            if isinstance(d, list):
                items = d
        except Exception as e:
            say('::warning::GEMINI PAID API: could not read the tagged prompts file, using the package scenes:', e)
    if items is None:
        items = pkg.get('scenes') or []
    texts = []
    for it in items:
        t = ''
        if isinstance(it, str):
            t = it
        elif isinstance(it, dict):
            t = next((str(it[k]) for k in ('prompt', 'text', 'flow_prompt', 'image_prompt', 'description') if it.get(k)), '')
        if not t.strip():
            die('a scene has no image prompt text')
        texts.append(t)
    if not texts:
        die('no scenes / image prompts found in the package')
    if isinstance(pkg.get('scenes'), list) and len(pkg['scenes']) != len(texts):
        say('::warning::GEMINI PAID API: %d prompts but %d scenes in the package' % (len(texts), len(pkg['scenes'])))
    return texts


# ---------------------------------------------------------------- Google Drive (rclone)
def conf():
    c = os.environ.get('RCLONE_CONF', '')
    if not c:
        die('secret RCLONE_CONF is missing: Google Drive is needed for the batch queue')
    p = '/tmp/gemini_rclone.conf'
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.write(fd, c.encode())
    os.close(fd)
    return p


def root():
    return 'gdrive:%s/gemini-pending' % (os.environ.get('DRIVE_FOLDER') or 'FlowBatch')


def rc(args, inp=None, check=True):
    r = subprocess.run(['rclone'] + args + ['--config', conf(), '--retries', '3'], input=inp, capture_output=True)
    if check and r.returncode != 0:
        raise Fail('rclone %s failed: %s' % (args[0], r.stderr.decode('utf-8', 'replace')[-300:]))
    return r.stdout


def put_json(rel, obj):
    rc(['rcat', '%s/%s' % (root(), rel)], inp=json.dumps(obj, ensure_ascii=False, indent=1).encode())


def get_json(rel):
    return json.loads(rc(['cat', '%s/%s' % (root(), rel)]).decode())


def list_ids():
    r = rc(['lsf', '--dirs-only', root()], check=False).decode()
    return sorted(x.strip().strip('/') for x in r.split('\n') if x.strip() and not x.startswith('_'))


# ---------------------------------------------------------------- batch API
def submit_batch(model, items):
    body = {'batch': {'display_name': 'shorts-%d' % int(time.time()),
                      'input_config': {'requests': {'requests': [{'request': b, 'metadata': {'key': k}} for k, b in items]}}}}
    op = api('POST', '%s/models/%s:batchGenerateContent' % (API, model), body)
    if not op.get('name'):
        raise Fail('batch submit gave no job name: ' + json.dumps(op)[:300])
    return op['name']


def batch_items(texts, sheets, s, ratio, think):
    """[(key, request body)] for a batch job, one request per sheet, all with the same thinking level (None = nothing sent)."""
    return [('sheet_%d' % sh['i'], req_body(sheet_prompt([texts[j] for j in sh['scenes']], s), ratio, s['size'], think)) for sh in sheets]


def batch_status(name):
    op = api('GET', '%s/%s' % (API, name), timeout=120)
    st = str((op.get('metadata') or {}).get('state') or op.get('state') or '').upper()
    if 'SUCCEEDED' in st:
        return 'ok', op
    if any(x in st for x in ('FAILED', 'CANCELLED', 'EXPIRED')):
        return 'dead: ' + st, op
    if op.get('done') and op.get('error'):
        return 'dead: error ' + json.dumps(op['error'])[:200], op
    if op.get('done') and not st:
        return 'ok', op
    return 'wait', op


def batch_results(op, keys):
    r = op.get('response') or {}
    x = r.get('inlinedResponses') or r.get('inlined_responses') or {}
    if isinstance(x, dict):
        x = x.get('inlinedResponses') or x.get('inlined_responses') or []
    res = {}
    for pos, it in enumerate(x):
        k = (it.get('metadata') or {}).get('key') or (keys[pos] if pos < len(keys) else None)
        res[k] = it
    return res


# ---------------------------------------------------------------- run report
def run_info(texts, sheets, s, ratio):
    return dict(mode=s['mode'], model=s['model'], size=s['size'], rows=s['rows'], cols=s['cols'], panel_ratio='%d:%d' % (s['w'], s['h']),
                sheet_ratio=ratio, sheet_shape=shape_of(*[int(x) for x in ratio.split(':')]), panel_shape=shape_of(s['w'], s['h']),
                upscale=s['upscale'], scenes=len(texts), sheets=len(sheets), run_id=os.environ.get('GITHUB_RUN_ID', ''),
                spending_cap_sheets=max_sheets())


def say_preflight(texts, sheets, s):
    """Prints what the run should cost BEFORE anything is sent."""
    batch = s['mode'] == 'batch'
    chars = [len(sheet_prompt([texts[j] for j in sh['scenes']], s)) for sh in sheets]
    pre = GR.preflight(chars, sheets, s['size'], batch)
    r = GR.rates()
    tot = sum(p['usd'] for p in pre)
    say('Gemini paid API: BEFORE sending: %d sheet(s) = %d API request(s); prompt sizes %s characters; spending cap %d sheets (GEMINI_MAX_SHEETS)' % (
        len(sheets), len(sheets), ', '.join(format(c, ',') for c in chars), max_sheets()))
    say('Gemini paid API: BEFORE sending: expected per sheet about %s (input ~%s tokens + %s image output tokens at size %s)%s; whole run about %s. '
        'This is a forecast, the real token counts are logged after each answer.' % (
            GR.money(pre[0]['usd'], r), format(pre[0]['input_tokens'], ','), format(pre[0]['image_tokens'], ','), s['size'],
            ' at batch price (%.0f%%)' % (r['GEMINI_BATCH_FACTOR'] * 100) if batch else '', GR.money(tot, r)))


def finish_report(texts, sheets, s, ratio, rdir):
    """Prints the full report and saves it (report.txt / report.json / run summary page). Never fails the run."""
    try:
        import upscale
        text, data = GR.build(run_info(texts, sheets, s, ratio), GR.LEDGER, upscale.events(), upscale.info())
        say(text)
        GR.save(rdir, text, data, GR.markdown(text, data))
    except Exception as e:  # noqa
        say('::warning::GEMINI PAID API: the run report could not be written (%s: %s); the pictures are not affected' % (type(e).__name__, str(e)[:200]))


# ---------------------------------------------------------------- commands
def cmd_detect(path):
    try:
        pkg = json.load(open(path, encoding='utf-8'))
    except Exception:
        return
    if not isinstance(pkg, dict) or norm_mode(pkg.get('image_mode')) not in MODE_NAMES:
        return
    s = settings(pkg)
    if pkg.get('gemini_ready'):
        mode = 'ready'
        out('sub', 'gemini-pending/%s/images' % pkg['gemini_ready'])
    else:
        mode = s['mode']
    out('mode', mode)
    pkg['image_mode'] = 'flow'   # the prepare job then makes the tagged prompts, voice and word timing as for Flow
    json.dump(pkg, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    say('::notice::Gemini paid API images: mode %s, grid %dx%d, panel %d:%d, size %s, upscale to %s px, model %s, thinking %s' % (
        mode, s['rows'], s['cols'], s['w'], s['h'], s['size'], s['upscale'] or 'off', s['model'], s['thinking'] or 'model default'))
    say('Gemini paid API: the pictures of this run are made by API requests with GEMINI_PAID_API_KEY (images only), not by the Google Flow app. '
        'The prompt/voice steps after this one reuse the Flow prompt format internally; their log lines are relabelled "Gemini paid API".')


def cmd_peek(path):
    """Prints now | batch | ready when the package asks for paid Gemini images, nothing otherwise. Changes nothing. A bad setting exits 1."""
    try:
        pkg = json.load(open(path, encoding='utf-8'))
    except Exception:
        return
    if not isinstance(pkg, dict) or norm_mode(pkg.get('image_mode')) not in MODE_NAMES:
        return
    s = settings(pkg)
    print('ready' if pkg.get('gemini_ready') else s['mode'])


def cmd_fetch(rid, dest):
    """Copies the sliced pictures and the saved voice / word timing of a record from Drive into dest/images and dest/prep."""
    os.makedirs(os.path.join(dest, 'images'), exist_ok=True)
    os.makedirs(os.path.join(dest, 'prep'), exist_ok=True)
    rc(['copy', '%s/%s/images' % (root(), rid), os.path.join(dest, 'images')])
    rc(['copy', '%s/%s/prep' % (root(), rid), os.path.join(dest, 'prep')], check=False)
    n = len([x for x in os.listdir(os.path.join(dest, 'images')) if x.startswith('scene_')])
    if not n:
        die('no Gemini paid API pictures found on Drive for record %s' % rid)
    say('Gemini paid API: %d pictures and %d prep files fetched for %s' % (n, len(os.listdir(os.path.join(dest, 'prep'))), rid))


def cmd_flowmode():
    raw = sys.stdin.read()
    try:
        pkg = json.loads(raw)
    except Exception:
        sys.stdout.write(raw)
        return
    if isinstance(pkg, dict) and norm_mode(pkg.get('image_mode')) in MODE_NAMES:
        pkg['image_mode'] = 'flow'
    sys.stdout.write(json.dumps(pkg, ensure_ascii=False))


def save_raw_sheet(data, rdir, sheet_no, attempt):
    """The generated SHEET exactly as the API returned it (the original bytes, nothing re-compressed), before it is sliced. For debugging
    the slicer, the prompts and the upscaler: report/sheets/sheet_<n>_try_<k>.<png|jpg>."""
    try:
        from PIL import Image
        d = os.path.join(rdir, 'sheets')
        os.makedirs(d, exist_ok=True)
        fmt = (Image.open(io.BytesIO(data)).format or 'PNG').lower()
        path = os.path.join(d, 'sheet_%d_try_%d.%s' % (sheet_no, attempt, {'jpeg': 'jpg'}.get(fmt, fmt)))
        with open(path, 'wb') as f:
            f.write(data)
        say('Gemini paid API debug: sheet %d try %d saved as returned by the API (%s KB): report/sheets/%s' % (
            sheet_no, attempt, format(round(len(data) / 1024), ','), os.path.basename(path)))
    except Exception as e:  # noqa
        say('::warning::GEMINI PAID API: could not save the generated sheet %d for the debug files: %s' % (sheet_no, e))


def save_dbg_panel(img, dbg, folder, scene_no, ext):
    """One panel for the debug files: report/<folder>/scene_<NN>.<ext>. Never fails the run."""
    if not dbg:
        return
    try:
        d = os.path.join(dbg, folder)
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, 'scene_%02d.%s' % (scene_no, ext))
        if ext == 'jpg':
            img.convert('RGB').save(path, 'JPEG', quality=95, optimize=True)
        else:
            img.save(path)
    except Exception as e:  # noqa
        say('::warning::GEMINI PAID API: could not save panel %s of scene %s for the debug files: %s' % (folder, scene_no, e))


def gen_sheet(sh, texts, s, ratio, attempt=1, rdir=None):
    """One API request (one sheet). Returns (panels, error). Every try is logged and added to the run report, also a failed one."""
    n = sh['i'] + 1
    scenes = [j + 1 for j in sh['scenes']]
    prompt = sheet_prompt([texts[j] for j in sh['scenes']], s)
    e = {'sheet': n, 'attempt': attempt, 'scenes': scenes, 'prompt_chars': len(prompt), 'model': s['model'], 'http': None, 'ok': False, 'error': '',
         'seconds': 0.0, 'usage': GR.usage_of(None), 'cost': {'total': 0.0, 'estimated_tokens': False}, 'finish': '', 'model_version': '',
         'sent_at': datetime.datetime.utcnow().strftime('%H:%M:%S UTC')}
    if rdir:
        try:
            os.makedirs(rdir, exist_ok=True)
            with open(os.path.join(rdir, 'sheet_%d_prompt%s.txt' % (n, '' if attempt == 1 else '_try_%d' % attempt)), 'w', encoding='utf-8') as f:
                f.write(prompt)
        except Exception:
            pass
    say('Gemini paid API: sheet %d try %d: sending API request generateContent (scenes %s, %s characters, %s, panels %s %d:%d, size %s, thinking %s, model %s)' % (
        n, attempt, scenes, format(len(prompt), ','), 'sheet shape ' + ratio_text(ratio), shape_of(s['w'], s['h']), s['w'], s['h'], s['size'],
        s.get('thinking') or 'model default', s['model']))
    t0 = time.time()
    err = None
    panels = None
    try:
        resp = generate(s, prompt, ratio, 'sheet %d try %d' % (n, attempt))
        e['seconds'] = round(time.time() - t0, 1)
        e['http'] = 200
        e['usage'] = GR.usage_of(resp)
        if e['usage']['source'] == 'api':
            e['cost'] = GR.cost_of(e['usage'], batch=False, size=s['size'])
        cands = (resp or {}).get('candidates') or []
        e['finish'] = (cands[0].get('finishReason') or '') if cands else ''
        e['model_version'] = (resp or {}).get('modelVersion', '')
        u = e['usage']
        say('Gemini paid API: sheet %d try %d: answer in %.1f s (HTTP 200, finish %s, model version %s); tokens: input %s, image output %s, thinking %s, total %s' % (
            n, attempt, e['seconds'], e['finish'] or '-', e['model_version'] or '-', format(u['prompt'], ','), format(u['image_out'], ','),
            format(u['thinking'], ','), format(u['total'], ',')) if u['source'] == 'api' else
            'Gemini paid API: sheet %d try %d: answer in %.1f s (HTTP 200) but the API gave no token counts (usageMetadata missing)' % (n, attempt, e['seconds']))
        data = image_from(resp)
        if not data:
            err = why_none(resp)
        else:
            e['sheet_bytes'] = len(data)
            if rdir:
                save_raw_sheet(data, rdir, n, attempt)
            info = {}
            try:
                panels = slice_sheet(data, s, len(sh['scenes']), sheet_no=n, scenes=scenes, info=info, dbg=rdir)
            finally:
                e['slice'] = info
                e['sheet_px'] = info.get('sheet_px', [])
            e['ok'] = True
    except (ApiError, Fail) as x:
        err = str(x)
        if isinstance(x, ApiError):
            e['http'] = x.code
        e['seconds'] = round(time.time() - t0, 1)
    except Exception as x:  # noqa
        err = 'unusable image: ' + str(x)[:150]
        e['seconds'] = round(time.time() - t0, 1)
    if err:
        e['error'] = err
        e['ok'] = False
        panels = None
        if e['usage']['source'] != 'api':
            e['cost'] = {'total': 0.0, 'estimated_tokens': False}
        say('::warning::GEMINI PAID API: sheet %d try %d failed after %.1f s: %s%s' % (
            n, attempt, e['seconds'], err, ('; the answer WAS generated and is normally billed (est. %s)' % GR.money(e['cost']['total'])) if e['usage']['source'] == 'api' else ''))
    GR.add(e)
    say('Gemini paid API: ' + GR.entry_line(e))
    return panels, err


def run_now(texts, sheets, s, ratio, outdir):
    os.makedirs(os.path.join(outdir, 'images'), exist_ok=True)
    rdir = os.path.join(outdir, 'report')
    todo = sheets
    bad = []
    try:
        for attempt in (1, 2):
            count_calls(len(todo))
            say('Gemini paid API: try %d: sending %d API request(s) for sheet(s) %s, 3 at the same time' % (attempt, len(todo), [sh['i'] + 1 for sh in todo]))
            with ThreadPoolExecutor(max_workers=3) as ex:
                results = list(ex.map(lambda sh: gen_sheet(sh, texts, s, ratio, attempt, rdir), todo))
            bad = []
            for sh, (panels, err) in zip(todo, results):
                if err:
                    bad.append((sh, err))
                    continue
                for j, p in zip(sh['scenes'], panels):
                    p.save(os.path.join(outdir, 'images', 'scene_%02d.png' % (j + 1)))
            if not bad:
                say('Gemini paid API: all %d sheets done' % len(sheets))
                return
            for sh, err in bad:
                say('::warning::GEMINI PAID API: sheet %d (scenes %s) failed: %s' % (sh['i'] + 1, [j + 1 for j in sh['scenes']], err))
            if attempt == 2:
                break
            say('Gemini paid API: retrying the failed sheet(s) once after 20 s (a retry is a new paid request)')
            time.sleep(20)
            todo = [sh for sh, _ in bad]
        die('sheets still failing after their one retry: ' + '; '.join('sheet %d: %s' % (sh['i'] + 1, err) for sh, err in bad) +
            '. Nothing more was spent.')
    finally:
        finish_report(texts, sheets, s, ratio, rdir)


def run_batch(pkg, texts, sheets, s, ratio, opt):
    conf()
    origin = opt.get('--origin') or 'standalone'
    prep = opt.get('--prep')
    rdir = os.path.join(opt.get('--out', 'gemini_out'), 'report')
    rid = time.strftime('%Y%m%d-%H%M%S', time.gmtime()) + '-' + (os.environ.get('GITHUB_RUN_ID') or 'local')
    if origin == 'batch' and opt.get('--name'):
        rid += '-' + re.sub(r'[^A-Za-z0-9_-]+', '_', opt['--name'])[:40]
    count_calls(len(sheets))
    # detect rewrote image_mode to flow on disk: store the Gemini mode so the render run is detected again
    put_json('%s/package.json' % rid, dict(pkg, image_mode='gemini_paid'))
    # The voice and the word timing are made ONCE (in the prepare step of this run). They are saved here and the render run takes them
    # from Drive, so no second voice is made. Saved BEFORE the batch is submitted, so a failure here costs nothing.
    if prep and os.path.isdir(prep) and any(x.startswith('shorts_flow') for x in os.listdir(prep)):
        rc(['copy', prep, '%s/%s/prep' % (root(), rid), '--include', 'shorts_flow*'])
        say('Gemini paid API: voice, word timing and tagged prompts saved on Drive (record %s/prep)' % rid)
    else:
        say('::warning::GEMINI PAID API: no prepared voice found to save; the render run will make the voice itself')
    items = batch_items(texts, sheets, s, ratio, s.get('thinking'))
    say('Gemini paid API: submitting ONE batch job (batchGenerateContent) with %d sheet request(s), model %s, thinking %s' % (
        len(items), s['model'], s.get('thinking') or 'model default'))
    try:
        name = submit_batch(s['model'], items)
    except ApiError as x:
        if not think_refused(x, s.get('thinking')):
            raise
        say('::warning::GEMINI PAID API: the API refused thinkingLevel "%s" in the batch (%s). Submitting the batch again WITHOUT it, so the model '
            'thinks at its own default level (costs a little more). Fix or remove "gemini_thinking" in the package.' % (s['thinking'], str(x)[:200]))
        s['thinking'] = None   # the record below keeps this, so a retry of a failed sheet does not send the refused setting again
        name = submit_batch(s['model'], batch_items(texts, sheets, s, ratio, None))
    rec = {'id': rid, 'created': int(time.time()), 'status': 'pending', 'settings': s, 'texts': texts, 'sheets': sheets,
           'batch': {'name': name, 'idx': [sh['i'] for sh in sheets], 'submitted': int(time.time())},
           'origin': origin, 'name': opt.get('--name') or '',
           'scheduled': bool(pkg.get('publish_at')), 'run': os.environ.get('GITHUB_RUN_ID', '')}
    try:
        put_json('%s/record.json' % rid, rec)
    except Exception as e:
        die('batch %s WAS SUBMITTED but its Drive record could not be saved (%s). Note the job name.' % (name, e))
    say('::notice::Gemini paid API batch submitted: %s (%d sheets). Record %s. gemini_check.yml renders the reel when it is done. '
        'Tokens and cost are logged there when the batch finishes.' % (name, len(sheets), rid))
    try:
        os.makedirs(rdir, exist_ok=True)
        for sh in sheets:
            with open(os.path.join(rdir, 'sheet_%d_prompt.txt' % (sh['i'] + 1)), 'w', encoding='utf-8') as f:
                f.write(sheet_prompt([texts[j] for j in sh['scenes']], s))
        with open(os.path.join(rdir, 'report.txt'), 'w', encoding='utf-8') as f:
            f.write('Gemini paid API batch submitted: %s\nrecord %s, %d sheets, model %s, size %s\nTokens and the estimated cost are logged by Gemini Check when the batch finishes.\n' % (
                name, rid, len(sheets), s['model'], s['size']))
    except Exception:
        pass
    out('record', rid)


def cmd_run(args):
    opt = dict(zip(args[::2], args[1::2]))
    pkg = json.load(open(opt['--package'], encoding='utf-8'))
    s = settings(pkg)
    texts = load_prompts(pkg, opt.get('--prompts'))
    texts, changed = fit_shape_words(texts, s)
    if changed:
        say('Gemini paid API: the words "square frame" in the style sentence were changed to the real panel shape (%d:%d) in %d scene text(s)' % (
            s['w'], s['h'], changed))
    per = s['rows'] * s['cols']
    sheets = [{'i': i, 'scenes': list(range(k, min(k + per, len(texts)))), 'ok': False, 'tries': 1} for i, k in enumerate(range(0, len(texts), per))]
    ratio = sheet_ratio(s)
    say('Gemini paid API: %d scenes -> %d sheets of %dx%d, sheet ratio %s, panel %d:%d, size %s, upscale to %s px, mode %s, model %s' %
        (len(texts), len(sheets), s['rows'], s['cols'], ratio, s['w'], s['h'], s['size'], s['upscale'] or 'off', s['mode'], s['model']))
    say('Gemini paid API: sheet layout: ' + layout_text(s, ratio) + ('; the sheet shape is the closest ratio the API supports to %dx%d panels of %d:%d' % (
        s['rows'], s['cols'], s['w'], s['h'])))
    say('Gemini paid API: thinking level %s (generationConfig.thinkingConfig.thinkingLevel). Hidden thinking tokens are billed as text output, about $3 per 1M; '
        'the real thinking tokens of every sheet are logged with its answer.' % (
            ('"%s"' % s['thinking']) if s['thinking'] else 'NOT SENT (the model uses its own default, "medium" for gemini-nano-banana-2.1)'))
    if per > 1:
        say('Gemini paid API: dividers: flat magenta lines of about %g%% of the sheet width (thin on purpose, the panels keep the space); '
            'the last sheet holds %d picture(s)%s' % (
                s['gutter'], len(sheets[-1]['scenes']), '' if len(sheets[-1]['scenes']) == per else ', the other %d panel(s) are grey filler but still billed' % (per - len(sheets[-1]['scenes']))))
    say('Gemini paid API: key GEMINI_PAID_API_KEY is %s in this step (value never printed). It is used for these picture requests only; '
        'the voiceover and everything else use the free-tier GEMINI_API_KEY keys in other steps.' % ('present' if os.environ.get('GEMINI_PAID_API_KEY', '').strip() else 'MISSING'))
    say_preflight(texts, sheets, s)
    if s['mode'] == 'now':
        run_now(texts, sheets, s, ratio, opt.get('--out', 'gemini_out'))
    else:
        run_batch(pkg, texts, sheets, s, ratio, opt)


def fail_rec(rec, rid, msg):
    rec['status'] = 'failed'
    rec['error'] = msg
    put_json('%s/record.json' % rid, rec)
    say('::error::GEMINI PAID API BATCH FAILED: package record %s, job %s: %s. Nothing was regenerated at full price.' % (rid, (rec.get('batch') or {}).get('name'), msg))
    FAILED.append(rid)


def check_one(rid):
    rec = get_json('%s/record.json' % rid)
    if rec.get('status') != 'pending':
        return
    s = rec['settings']
    ratio = sheet_ratio(s)
    b = rec['batch']
    age_h = (time.time() - b['submitted']) / 3600.0
    try:
        st, op = batch_status(b['name'])
    except ApiError as e:
        if e.code == 404:
            return fail_rec(rec, rid, 'job not found (expired?) %s' % e)
        say('::warning::%s: could not read the batch status now (%s), will try again' % (rid, e))
        return
    if st == 'wait':
        if age_h > EXPIRE_H:
            return fail_rec(rec, rid, 'not finished after %d h (Gemini batch jobs expire after 48 h)' % EXPIRE_H)
        say('%s: Gemini paid API batch %s still running (%.1f h)' % (rid, b['name'], age_h))
        return
    if st.startswith('dead'):
        return fail_rec(rec, rid, st)
    res = batch_results(op, ['sheet_%d' % i for i in b['idx']])
    bad = []
    tmp = tempfile.mkdtemp()
    dbg = os.path.join(tmp, 'report')   # debug files, copied to Drive <record>/report at the end
    for i in b['idx']:
        sh = rec['sheets'][i]
        try:
            it = res.get('sheet_%d' % i)
            if not it:
                raise Fail('no result returned for this sheet')
            if it.get('error'):
                raise Fail('API error ' + json.dumps(it['error'])[:200])
            u = GR.usage_of(it.get('response'))
            c = GR.cost_of(u, batch=True, size=s['size'])
            sh['usage'] = u
            sh['cost_usd'] = c['total']
            say('%s: Gemini paid API batch, sheet %d: tokens input %s, image output %s, thinking %s, total %s; estimated %s at batch price%s' % (
                rid, i + 1, format(u['prompt'], ','), format(u['image_out'], ','), format(u['thinking'], ','), format(u['total'], ','), GR.money(c['total']),
                ' (token counts not given by the API, published per-picture tokens used)' if c['estimated_tokens'] else ''))
            data = image_from(it.get('response'))
            if not data:
                raise Fail(why_none(it.get('response')))
            save_raw_sheet(data, dbg, i + 1, sh['tries'])
            panels = slice_sheet(data, s, len(sh['scenes']), sheet_no=i + 1, scenes=[j + 1 for j in sh['scenes']], dbg=dbg)
        except Fail as e:
            bad.append((i, str(e)))
            continue
        except Exception as e:
            bad.append((i, 'unusable image: ' + str(e)[:150]))
            continue
        d = os.path.join(tmp, 'images')
        os.makedirs(d, exist_ok=True)
        for j, p in zip(sh['scenes'], panels):
            p.save(os.path.join(d, 'scene_%02d.png' % (j + 1)))
        rc(['copy', d, '%s/%s/images' % (root(), rid)])
        sh['ok'] = True
    if os.path.isdir(dbg):
        try:
            rc(['copy', dbg, '%s/%s/report' % (root(), rid)])
            say('%s: Gemini paid API debug files (sheets as returned, panels before and after the upscaler) saved on Drive: %s/report' % (rid, rid))
        except Exception as e:  # noqa
            say('::warning::%s: could not save the debug files on Drive: %s' % (rid, str(e)[:200]))
    try:
        import upscale
        ev = upscale.events()
        if ev:
            say('%s: upscaler: %d pictures, Real-ESRGAN ok %d, plain Lanczos because of an ERROR %d' % (
                rid, len(ev), sum(1 for x in ev if x['method'] == 'Real-ESRGAN'), sum(1 for x in ev if 'FAILED' in x['method'])))
            for x in ev:
                if x.get('error'):
                    say('::warning::%s: upscaler error for %s: %s' % (rid, x['tag'], x['error']))
    except Exception:
        pass
    if bad:
        final = [(i, m) for i, m in bad if rec['sheets'][i]['tries'] >= 2]
        if final:
            return fail_rec(rec, rid, 'sheets failed after their retry: ' + '; '.join('sheet %d: %s' % (i + 1, m) for i, m in final))
        for i, m in bad:
            say('::warning::%s: sheet %d failed (%s), one retry in a small batch' % (rid, i + 1, m))
        count_calls(len(bad))
        think = s.get('thinking')
        if think and any('think' in m.lower() for _, m in bad):
            say('::warning::%s: a sheet error mentions thinking, so the retry is sent WITHOUT thinkingLevel "%s" (the model default thinking costs a little more)' % (rid, think))
            think = None
            s['thinking'] = None   # s is rec['settings']: saved below, so nothing sends the refused setting again
        items = [('sheet_%d' % i, req_body(sheet_prompt([rec['texts'][j] for j in rec['sheets'][i]['scenes']], s), ratio, s['size'], think)) for i, _ in bad]
        name = submit_batch(s['model'], items)
        rec['batch'] = {'name': name, 'idx': [i for i, _ in bad], 'submitted': int(time.time())}
        for i, _ in bad:
            rec['sheets'][i]['tries'] += 1
        put_json('%s/record.json' % rid, rec)
        return
    rec['status'] = 'ready'
    put_json('%s/record.json' % rid, rec)
    costs = [x.get('cost_usd', 0.0) for x in rec['sheets'] if 'cost_usd' in x]
    if costs:
        scenes = len(rec.get('texts') or []) or 1
        say('%s: Gemini paid API batch total: %d sheets, estimated %s (about %s per sheet, %s per picture, batch price). Check Google AI Studio > Usage and billing for the real charge.' % (
            rid, len(costs), GR.money(sum(costs)), GR.money(sum(costs) / len(costs)), GR.money(sum(costs) / scenes)))
    say('%s: all %d sheets are ready, images on Drive' % (rid, len(rec['sheets'])))


def gh_busy():
    r = subprocess.run(['gh', 'run', 'list', '--workflow', 'shorts.yml', '--limit', '30', '--json', 'status', '--jq',
                        '[.[] | select(.status != "completed")] | length'], capture_output=True, text=True)
    if r.stdout.strip() != '0':
        say('A Hindi Shorts run is going or waiting (or gh failed: %s); the next package waits.' % r.stderr.strip()[:200])
        return True
    return False


def epoch(iso):
    try:
        d = datetime.datetime.fromisoformat(str(iso).replace('Z', '+00:00'))
        if d.tzinfo is None:
            d = d.replace(tzinfo=datetime.timezone.utc)
        return d.timestamp()
    except Exception:
        return 0


def dispatch_batch(items):
    """Batch reels: the package goes back into jobs/batch/ on main (with gemini_ready) and Shorts Batch is started; it renders the reel from
    the Drive pictures and saves it in reels/ready/, where the Reel Scheduler posts it as before."""
    repo = os.environ.get('GITHUB_REPOSITORY')
    started = False
    for _, rid, rec in items:
        pkg = get_json('%s/package.json' % rid)
        pkg['gemini_ready'] = rid
        base = re.sub(r'[^A-Za-z0-9_.-]+', '_', rec.get('name') or rid)
        content = base64.b64encode(json.dumps(pkg, ensure_ascii=False, indent=1).encode()).decode()
        r = subprocess.run(['gh', 'api', '-X', 'PUT', 'repos/%s/contents/jobs/batch/%s.json' % (repo, base),
                            '-f', 'message=Gemini images ready: %s [skip ci]' % base, '-f', 'content=' + content, '-f', 'branch=main'],
                           capture_output=True)
        if r.returncode != 0:
            say('::error::GEMINI PAID API: could not put %s back into jobs/batch: %s' % (base, r.stderr.decode('utf-8', 'replace')[:300]))
            FAILED.append(rid)
            continue
        rec['status'] = 'dispatched'
        put_json('%s/record.json' % rid, rec)
        started = True
        say('::notice::Images ready, batch package %s is back in jobs/batch/ for the render' % base)
    if started:
        r = subprocess.run(['gh', 'workflow', 'run', 'shorts_batch.yml', '--ref', 'main'], capture_output=True)
        if r.returncode != 0:
            say('::error::GEMINI PAID API: could not start Shorts Batch: %s. Run it by hand.' % r.stderr.decode('utf-8', 'replace')[:300])
            FAILED.append('shorts_batch')


def dispatch_next(ids):
    ready = []
    for rid in ids:
        try:
            rec = get_json('%s/record.json' % rid)
        except Exception:
            continue
        if rec.get('status') == 'ready':
            ready.append((rec['created'], rid, rec))
    ready.sort(key=lambda x: x[0])
    dispatch_batch([x for x in ready if x[2].get('origin') == 'batch'])
    ready = [x for x in ready if x[2].get('origin') != 'batch']
    if not ready or gh_busy():
        return
    _, rid, rec = ready[0]
    pkg = get_json('%s/package.json' % rid)
    pkg['gemini_ready'] = rid
    now = time.time()
    delay = float(os.environ.get('GEMINI_READY_DELAY_MIN') or 20) * 60
    interval = float(os.environ.get('SHORTS_INTERVAL_HOURS') or 1.75) * 3600
    slot = None
    if pkg.get('publish_at'):
        orig = epoch(pkg['publish_at'])
        try:
            last = float(get_json('_schedule.json').get('last_epoch', 0))
        except Exception:
            last = 0
        slot = orig if orig > now + delay else max(last + interval, now + delay)
        pkg['publish_at'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(slot))
    payload = json.dumps({'package': json.dumps(pkg, ensure_ascii=False)})
    if len(payload) > 64000:
        return fail_rec(rec, rid, 'package is too long for a workflow input (%d characters)' % len(payload))
    r = subprocess.run(['gh', 'workflow', 'run', 'shorts.yml', '--ref', os.environ.get('GH_REF') or 'main', '--json'],
                       input=payload.encode(), capture_output=True)
    if r.returncode != 0:
        say('::error::GEMINI PAID API: could not start Hindi Shorts for %s: %s' % (rid, r.stderr.decode('utf-8', 'replace')[:300]))
        FAILED.append(rid)
        return
    rec['status'] = 'dispatched'
    put_json('%s/record.json' % rid, rec)
    if slot:
        put_json('_schedule.json', {'last_epoch': max(last, slot)})
    say('::notice::Images ready, Hindi Shorts started for %s%s' % (rid, (', posts at ' + pkg['publish_at']) if pkg.get('publish_at') else ' (posts as soon as the video is ready)'))


def cmd_check():
    if not os.environ.get('RCLONE_CONF'):
        say('No RCLONE_CONF, nothing to check')
        return
    ids = list_ids()
    say('Gemini paid API records on Drive: %d' % len(ids))
    for rid in ids:
        try:
            check_one(rid)
        except Exception as e:
            say('::warning::%s: %s (will try again next time)' % (rid, e))
    dispatch_next(ids)
    if FAILED:
        die('failed: ' + ', '.join(FAILED))


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else ''
    if cmd == 'detect':
        cmd_detect(a[1])
    elif cmd == 'peek':
        cmd_peek(a[1])
    elif cmd == 'fetch':
        cmd_fetch(a[1], a[2])
    elif cmd == 'run':
        cmd_run(a[1:])
    elif cmd == 'check':
        cmd_check()
    elif cmd == 'flowmode':
        cmd_flowmode()
    else:
        die('use: detect | peek | fetch | run | check | flowmode')
