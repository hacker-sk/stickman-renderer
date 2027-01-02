"""On top of stock_timing.py: faster footage search and better judging.
- APIs and the sites that usually deliver are searched first; the other video sites only when that gives fewer than
  MIN_POOL results or nothing passes.
- A page is never loaded twice, link words match whole words, a site is dropped after EMPTY_LIMIT empty searches in a
  row, and one site search gets about SITE_SECONDS.
- Videos are judged from 4 moments in a 2x2 picture, and all footage of one scene goes to Gemini in one request.
Green screens and overlays search as before.
Run: python pipeline/stock_search.py jobs/stock.json"""
import base64
import io
import re
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_timing  # noqa: E402  (installs the earlier layers)
from pipeline import stock_director as director  # noqa: E402

stock_log, sync = stock_timing.stock_log, stock_timing.sync
sv, fx = sync.sv, sync.fx
lib, web = sv.lib, sv.web

REMOVED = ('videezy', 'isorepublic', 'dareful')
for _name in REMOVED:
    web.SITES.pop(_name, None)
FAST = {'video': ('mixkit', 'coverr_web'), 'meme': ('tenor_web', 'gifer')}
SITE_SECONDS, EMPTY_LIMIT, MIN_POOL, PER_FOOTAGE = 20, 3, 6, 20
CELL, REQUEST_BYTES = 384, 12_000_000
PAGES, LINKED, EMPTY, STRIPS, READY, TRIMMED = {}, {}, {}, {}, {}, {}


# ------------------------------------------------------------------ one browser per fast site, so they run side by side
LOCAL = threading.local()
WORKERS = {n: ThreadPoolExecutor(max_workers=1) for names in FAST.values() for n in names}
_main_page, _main_close = web.page, web.close


def page():
    if threading.current_thread() is threading.main_thread():
        return _main_page()
    if getattr(LOCAL, 'page', None) is None:
        from playwright.sync_api import sync_playwright
        LOCAL.pw = sync_playwright().start()
        LOCAL.browser = LOCAL.pw.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        context = LOCAL.browser.new_context(viewport={'width': 1280, 'height': 900}, accept_downloads=True)
        context.route('**/*', web.route)
        p = context.new_page()
        context.on('page', lambda other: other.close() if other != p else None)
        p.on('dialog', lambda d: d.dismiss())
        LOCAL.page = p
    return LOCAL.page


def _stop():
    if getattr(LOCAL, 'page', None) is not None:
        LOCAL.browser.close()
        LOCAL.pw.stop()
        LOCAL.page = None


def close():
    for worker in WORKERS.values():
        try:
            worker.submit(_stop).result(timeout=30)
        except Exception as e:  # noqa
            web.warn('browser close: ' + str(e)[:100])
    _main_close()


# ------------------------------------------------------------------ website search
def load(url, ext, deadline):
    if not web.allowed(url):
        raise PermissionError('robots.txt asks programs not to open this page')
    p = web.page()
    seen = []
    pattern = re.compile(r'\.(' + ext + r')(\?|$)', re.I)
    listen = lambda r: seen.append(r.url) if pattern.search(r.url) else None
    p.on('response', listen)
    try:
        resp = p.goto(url, timeout=int(max(3.0, deadline - time.time()) * 1000), wait_until='domcontentloaded')
        p.wait_for_timeout(1200)
        if web.blocked(p, resp):
            raise PermissionError('site asks for a human check')
        web.clear_popups(p)
        for _ in range(3):
            if time.time() > deadline - 1:
                break
            p.mouse.wheel(0, 1600)
            p.wait_for_timeout(600)
        media, links = p.evaluate(web.HARVEST, ext)
        return list(dict.fromkeys(media + seen)), links
    finally:
        p.remove_listener('response', listen)


load_logged = stock_log.timed('website page', load, lambda url, *a: url, lambda r: '%d files' % len(r[0]), announce=True)


def visit(url, ext, deadline):
    """(files, links, loaded now). A page already opened in this run is not opened again."""
    if (url, ext) in PAGES:
        return PAGES[(url, ext)] + (False,)
    try:
        PAGES[(url, ext)] = load_logged(url, ext, deadline)
    except Exception:
        PAGES[(url, ext)] = ([], [])
        raise
    return PAGES[(url, ext)] + (True,)


def matches(link, words):
    """Whole words only: "man" does not match "woman"."""
    parts = set(re.split(r'[^a-z0-9]+', urlparse(link).path.lower()))
    return any(w in parts or w + 's' in parts for w in words if len(w) > 2)


def linked(name, link, url, ext, kind, deadline):
    if (name, link) not in LINKED:
        media, _, fresh = visit(link, ext, deadline)
        got = web.own_files(name, media, url)
        # the Download button needs the page to be open, and may wait 8 s
        if not got and kind != 'meme' and fresh and deadline - time.time() > 9:
            saved = web.press_download(link, ext)
            got = [saved] if saved else []
        LINKED[(name, link)] = got[:1]
    return LINKED[(name, link)]


def site_search(name, q):
    if name not in web.SITES or name in web._STATE['dead']:
        return []
    kind, template, _ = web.SITES[name]
    ext, limit = web.EXT[kind], 6 if kind == 'meme' else 3
    words = re.sub(r'[^\w\s-]', ' ', q.lower()).split()
    if not words:
        return []
    deadline = time.time() + SITE_SECONDS
    try:
        for text in dict.fromkeys([' '.join(words), ' '.join(words[-2:]), words[-1]]):
            if deadline - time.time() < 3:
                break
            url = template.format(slug=quote('-'.join(text.split())), q=quote(text))
            media, links, _ = visit(url, ext, deadline)
            files = web.own_files(name, media, url)
            if not files:
                host = urlparse(url).netloc
                follow = [l for l in links if urlparse(l).netloc == host and l.split('#')[0] != url and matches(l, words)]
                for link in list(dict.fromkeys(follow))[:3]:
                    if deadline - time.time() < 3:
                        break
                    files = files + linked(name, link, url, ext, kind, deadline)
                    if len(files) >= 2:
                        break
            if files:
                EMPTY[name] = web._STATE['fails'][name] = 0
                return [lib.cand(name, kind, u, '', name, url) for u in files[:limit]]
    except PermissionError as e:
        web._STATE['dead'].add(name)
        web.warn(name + ': ' + str(e))
        return []
    except Exception as e:  # noqa
        if deadline - time.time() > 1:  # a real failure, not our own time limit
            fails = web._STATE['fails']
            fails[name] = fails.get(name, 0) + 1
            if fails[name] >= 2:
                web._STATE['dead'].add(name)
            web.warn(name + ': ' + lib.redact(e).split('\n')[0])
    EMPTY[name] = EMPTY.get(name, 0) + 1
    if EMPTY[name] >= EMPTY_LIMIT:
        web._STATE['dead'].add(name)
        web.warn('%s: left out after %d empty searches' % (name, EMPTY_LIMIT))
    return []


web.page, web.close, web.search = page, close, site_search


# ------------------------------------------------------------------ candidates for one footage
def order(lists, skip):
    lists = [[c for c in l if c['url'] not in skip] for l in lists]
    lists = sorted([l for l in lists if l], key=lambda l: sv.USED.get(l[0]['provider'], 0))
    return [l[i] for i in range(3) for l in lists if i < len(l)]


def first_search(queries, kinds, skip):
    """APIs and the usual sites, all sites working at once."""
    sites = [n for k in kinds for n in FAST.get(k, ())]
    waiting = [[WORKERS[n].submit(web.search, n, q) for n in sites] for q in queries]
    fns = []
    for kind in kinds:
        fns += [x for x in lib.LIBS[kind] if (not x[1] or lib.env(x[1])) and x not in fns]
    out = []
    for q, futures in zip(queries, waiting):
        with ThreadPoolExecutor(max_workers=8) as ex:
            lists = list(ex.map(lambda x: sv.run_lib(x, q), fns))
        for f in futures:
            try:
                lists.append(f.result())
            except Exception as e:  # noqa
                sv.note('website search', e)
        own = []
        for kind, folder in (('video', 'video'), ('photo', 'image'), ('meme', 'meme')):
            if kind in kinds:
                own += [c for c in lib.mine(folder, q) if c['url'] not in skip]
        out.append((own + order(lists, skip))[:9])
    return out


def backup_search(queries, skip):
    """The other video sites, one after another, until there is enough."""
    names = [n for n, (k, _, _) in web.SITES.items() if k == 'video' and n not in FAST['video']]
    found = []
    for q in queries:
        for name in names:
            found += [c for c in web.search(name, q) if c['url'] not in skip]
            if len(found) >= MIN_POOL:
                return found
    return found


def merge(lists, pool=None):
    pool = dict(pool or {})
    for found in lists:
        for c in found[:7]:
            pool.setdefault(c['url'], c)
    return dict(list(pool.items())[:PER_FOOTAGE])


def pool_for(queries, kinds, source, skip):
    """(candidates, were the backup sites used)."""
    if source:
        return list(merge([sv.search(q, kinds, skip, source) for q in queries]).values()), True
    pool = merge(first_search(queries, kinds, skip))
    backup = False
    if 'video' in kinds and len(pool) < MIN_POOL:
        backup = True
        pool = merge([backup_search(queries, skip)], pool)
    return list(pool.values()), backup


# ------------------------------------------------------------------ 4 moments of a video in one picture
def run(cmd, seconds):
    return subprocess.run(cmd, capture_output=True, timeout=max(1.0, seconds), check=True).stdout


def strip(c):
    """(base64 JPEG of a 2x2 grid, the 4 times) or None, then the preview picture is used."""
    from PIL import Image, ImageDraw
    url = c['url']
    if url in STRIPS:
        return STRIPS[url]
    deadline = time.time() + 20
    agent = ['-user_agent', lib.UA['User-Agent']] if url.startswith('http') else []
    try:
        dur = float(run(['ffprobe', '-v', 'error', *agent, '-show_entries', 'format=duration', '-of', 'csv=p=0', url], 10))
        if dur < 0.8:
            raise ValueError('too short')
        times = [dur * x for x in (0.125, 0.375, 0.625, 0.875)]
        sheet = Image.new('RGB', (CELL * 2, CELL * 2))
        draw = ImageDraw.Draw(sheet)
        with tempfile.TemporaryDirectory() as folder:
            for i, t in enumerate(times):
                out = Path(folder) / ('%d.jpg' % i)
                run(['ffmpeg', '-y', '-loglevel', 'error', *agent, '-ss', '%.2f' % t, '-i', url, '-frames:v', '1', '-vf',
                     'scale=%d:%d:force_original_aspect_ratio=decrease' % (CELL, CELL), str(out)],
                    min(10.0, deadline - time.time()))
                im = Image.open(out).convert('RGB')
                x, y = i % 2 * CELL, i // 2 * CELL
                sheet.paste(im, (x + (CELL - im.width) // 2, y + (CELL - im.height) // 2))
                draw.rectangle((x, y, x + 16, y + 16), fill=(0, 0, 0))
                draw.text((x + 5, y + 3), str(i + 1), fill=(255, 255, 255))
        buf = io.BytesIO()
        sheet.save(buf, 'JPEG', quality=80)
        STRIPS[url] = (base64.b64encode(buf.getvalue()).decode(), times)
    except Exception:  # noqa
        STRIPS[url] = None
    return STRIPS[url]


def pictures(groups):
    videos = list({c['url']: c for g in groups for c in g['cands'] if c['kind'] == 'video'}.values())
    begin = time.time()
    with ThreadPoolExecutor(max_workers=8) as ex:
        made = sum(1 for s in ex.map(strip, videos) if s)
    if videos:
        sv.log('frame strips: %d of %d videos, %.1f s' % (made, len(videos), time.time() - begin))
    for g in groups:
        g['shown'] = []
        for c in g['cands']:
            s = STRIPS.get(c['url']) if c['kind'] == 'video' else None
            data = s[0] if s else director.small_thumb(c)  # one at a time: it shares a temp file
            if data:
                g['shown'].append((c, data, s[1] if s else None))


# ------------------------------------------------------------------ one request for many footages
RULES = ('You choose footage for a video. There are separate groups, each with its own line and wanted picture. Judge '
         'every candidate only against ITS OWN group, named by the letter in its id.\nA 2x2 picture is 4 moments of one '
         'video in order 1,2,3,4 (the small corner numbers are our labels, not part of the footage): judge the action '
         'across them and give "frame", the moment where the wanted action is best.\nScore EVERY candidate 0-10. 9-10: '
         'exactly the wanted subject, action and mood. 6-8: clearly shows the idea. 0-5: generic, only loosely related, '
         'blurry or full of text. A recognisable reaction moment that lands the joke counts as exact. Always 0-5, however '
         'good it looks: a screenshot or preview of a website or app; printed text that contradicts the line; a time of '
         'day or place that contradicts the line; music video, concert or film trailer footage of performers (a short '
         'reaction meme is fine). Set watermark true if a stock-site name or logo is printed across the picture. Give the '
         'point to frame as x,y between 0 and 1 (within one moment, not the whole 2x2 picture).\nReply as JSON {"scores": '
         '[{"id": "A0", "score": 7, "watermark": false, "focus": [0.5, 0.4], "frame": 2}]}')


def ask(chunk, audience):
    parts, table = [{'text': RULES + '\nAudience: ' + audience}], {}
    for letter, g in zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', chunk):
        parts.append({'text': 'Group %s. Line: %s\nWanted picture: %s\nFrame the centre of %s.' % (
            letter, g['line'], g['wanted'], g['focus_on'] or 'the main subject or face')})
        for i, (c, data, times) in enumerate(g['shown']):
            label = '%s%d' % (letter, i)
            parts += [{'text': label + ':'}, {'inlineData': {'mimeType': 'image/jpeg', 'data': data}}]
            table[label] = (g, c, times)
    try:
        j = sv.gemini_call(sv.VISION_MODELS, {'contents': [{'parts': parts}],
                                              'generationConfig': {'responseMimeType': 'application/json'}})
        rows = sv.gemini.extract_json(sv.gemini.response_text(j))['scores']
    except Exception as e:  # noqa
        sv.note('vision check (web clips skipped, they cannot be checked for watermarks)', e)
        for g in chunk:
            g['picks'] = [c for c, _, _ in g['shown'] if c['provider'] not in web.SITES or c['provider'] == 'tenor_web']
        return
    good = {id(g): [] for g in chunk}
    for b in rows:
        try:
            g, c, times = table.pop(str(b.get('id', '')).strip().rstrip(':').upper())
            score = float(b['score'])
            if score < director.MIN_SCORE or b.get('watermark'):
                continue
            f = b.get('focus') or [0.5, 0.5]
            pick = dict(c, focus=[min(1.0, max(0.0, float(f[0]))), min(1.0, max(0.0, float(f[1])))])
            if times and b.get('frame') in (1, 2, 3, 4):
                pick['start'] = max(0.0, times[b['frame'] - 1] - 0.4)
            good[id(g)].append((score, pick))
        except Exception:  # noqa  an unknown id or a broken row
            continue
    for g in chunk:
        rows = sorted(good[id(g)], key=lambda r: -r[0])
        g['picks'] = [p for _, p in rows]
        if rows:
            director.SCORES.append('- %s: best %.0f/10 (%s), %d options compared' % (
                g['wanted'][:60], rows[0][0], rows[0][1]['provider'], len(g['shown'])))


def judge(groups, audience):
    """Fills g['picks'] for every group, in as few requests as the size limit allows."""
    for g in groups:
        g['picks'] = []
    pictures(groups)
    chunk, size = [], 0
    for g in [g for g in groups if g['shown']]:
        mine = sum(len(d) for _, d, _ in g['shown'])
        if chunk and size + mine > REQUEST_BYTES:
            ask(chunk, audience)
            chunk, size = [], 0
        chunk.append(g)
        size += mine
    if chunk:
        ask(chunk, audience)


# ------------------------------------------------------------------ the footage search
def spec(scene, genre):
    typ = str(scene.get('type') or 'auto').lower()
    kinds = sv.KINDS.get(typ, ['video', 'photo'])
    if typ == 'words' or not kinds:
        return None
    if genre == 'history' and 'art' not in kinds:
        kinds = kinds + ['art']
    if typ == 'auto' and genre in ('comedy', 'roast', 'compilation'):
        kinds = ['meme', 'video']
    queries = scene.get('search') or []
    queries = ([queries] if isinstance(queries, str) else list(queries))[:3]
    wanted = str(scene.get('visual') or ', '.join(queries))
    source = scene.get('source')
    return {'kinds': kinds, 'queries': queries, 'wanted': wanted, 'source': source,
            'key': (scene['narration'], wanted, tuple(kinds), tuple(queries), source)}


def group(scene, s, cands):
    return {'line': scene['narration'], 'wanted': s['wanted'], 'focus_on': scene.get('focus_on', ''), 'cands': cands}


def find_assets(scene, genre, audience, skip, want):
    if str(scene.get('type') or 'auto').lower() == 'words':
        director.words_screen(scene)
        return []
    s = spec(scene, genre)
    if not s:
        return []
    ready = READY[s['key']].pop(0) if READY.get(s['key']) else None
    seen = set()
    for turn, (kinds, source) in enumerate(((s['kinds'], s['source']), (['video', 'photo', 'meme'], None))):
        if turn == 0 and ready:
            picks = [p for p in ready['picks'] if p['url'] not in skip]
            if picks:
                return picks
            cands, backup = ready['cands'], ready['backup']
        else:
            cands, backup = pool_for(s['queries'], kinds, source, skip | seen)
            g = group(scene, s, cands)
            judge([g], audience)
            if g['picks']:
                return g['picks']
        seen |= {c['url'] for c in cands}
        if 'video' in kinds and not backup:
            g = group(scene, s, list(merge([backup_search(s['queries'], skip | seen)]).values()))
            if g['cands']:
                judge([g], audience)
                if g['picks']:
                    return g['picks']
                seen |= {c['url'] for c in g['cands']}
    sv.note('scene', 'nothing relevant found, showing words instead: ' + s['wanted'])
    director.words_screen(scene)
    return []


def prepare(scene, genre, audience, skip):
    """Search every cut of a scene first, then have all of them judged together."""
    READY.clear()
    groups = []
    for c in scene.get('cuts') or []:
        if not c.get('search'):
            continue
        cut = dict(c, narration=scene['narration'])
        s = spec(cut, genre)
        if s:
            cands, backup = pool_for(s['queries'], s['kinds'], s['source'], skip)
            groups.append(dict(group(cut, s, cands), key=s['key'], backup=backup))
    if groups:
        judge(groups, audience)
    for g in groups:
        READY.setdefault(g['key'], []).append(g)


_search_assets = sync.search_assets


def search_assets(scene, genre, audience, skip, want):
    if scene.get('cuts'):
        try:
            prepare(scene, genre, audience, skip)
        except Exception as e:  # noqa  each cut then searches on its own
            READY.clear()
            sv.note('grouped search', e)
    return _search_assets(scene, genre, audience, skip, want)


# ------------------------------------------------------------------ a picked video starts at its best moment
_download = sync._download


def download(c, limit_mb=90):
    path = _download(c, limit_mb)
    start = c.get('start') or 0
    if not path or start <= 0.5 or c.get('kind') != 'video':
        return path
    if (str(path), start) not in TRIMMED:
        try:
            dur = fx.probe(path)[2]
            begin = min(start, max(0.0, dur - 2.0))
            out = sv.TMP / ('from_%03d.mp4' % len(TRIMMED))
            fx.ff('-ss', round(begin, 2), '-i', path, '-t', 6, '-an', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2',
                  '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out)
            TRIMMED[(str(path), start)] = out
        except Exception as e:  # noqa
            sv.note('start at best moment', e)
            return path
    return TRIMMED[(str(path), start)]


sync._find, sync.search_assets, sync._download = find_assets, search_assets, download

if __name__ == '__main__':
    sv.main()
