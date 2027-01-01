"""Free-download sites without a usable API: open the search page in a browser and take the media files it offers.
No logins and no CAPTCHA solving. A site that blocks automation is skipped for the rest of the run."""
from urllib.parse import quote, urlparse
import re

from pipeline.stock_providers import cand, redact

SITES = {
    'mixkit': ('video', 'https://mixkit.co/free-stock-video/{slug}/'),
    'coverr_web': ('video', 'https://coverr.co/s?q={q}'),
    'videezy': ('video', 'https://www.videezy.com/free-video/{slug}'),
    'vidsplay': ('video', 'https://www.vidsplay.com/?s={q}'),
    'life_of_vids': ('video', 'https://www.lifeofvids.com/?s={q}'),
    'dareful': ('video', 'https://dareful.com/?s={q}'),
    'beachfront': ('video', 'https://www.beachfrontbroll.com/search?q={q}'),
    'mixkit_sfx': ('audio', 'https://mixkit.co/free-sound-effects/{slug}/'),
    'tenor_web': ('meme', 'https://tenor.com/search/{slug}-gifs'),  # no API since June 2026
}

HARVEST = """(ext) => {
  const re = new RegExp('\\\\.(' + ext + ')(\\\\?|$)', 'i'), out = [], links = [];
  for (const el of document.querySelectorAll('*')) {
    for (const a of el.attributes) {
      if (re.test(a.value)) {
        const box = el.closest('video');
        out.push([new URL(a.value, location.href).href, box && box.poster ? box.poster : '']);
      }
    }
    if (el.tagName === 'A' && el.href) links.push(el.href);
  }
  return [out, links];
}"""

_STATE = {'pw': None, 'browser': None, 'page': None, 'dead': set(), 'turn': 0}
WARNINGS = []


def page():
    if _STATE['page'] is None:
        from playwright.sync_api import sync_playwright
        _STATE['pw'] = sync_playwright().start()
        _STATE['browser'] = _STATE['pw'].chromium.launch()
        _STATE['page'] = _STATE['browser'].new_page(viewport={'width': 1280, 'height': 900})
    return _STATE['page']


def close():
    if _STATE['browser']:
        _STATE['browser'].close()
        _STATE['pw'].stop()
        _STATE.update(pw=None, browser=None, page=None)


def visit(url, ext):
    p = page()
    resp = p.goto(url, timeout=25000, wait_until='domcontentloaded')
    p.wait_for_timeout(1500)
    title = p.title().lower()
    if (resp and resp.status in (401, 403, 429, 503)) or 'just a moment' in title or 'captcha' in title:
        raise PermissionError('site blocks automation')
    p.mouse.wheel(0, 2500)
    p.wait_for_timeout(800)
    return p.evaluate(HARVEST, ext)


def search(name, q):
    kind, template = SITES[name]
    if name in _STATE['dead']:
        return []
    ext = {'audio': 'mp3|wav', 'meme': 'gif'}.get(kind, 'mp4|webm')
    words = q.lower().split()
    slugs = ['-'.join(words)] + ([words[-1]] if len(words) > 1 and '{slug}' in template else [])
    found = []
    try:
        for slug in slugs:
            url = template.format(slug=quote(slug), q=quote(q))
            media, links = visit(url, ext)
            if not media:
                host = urlparse(url).netloc
                follow = [l for l in links if urlparse(l).netloc == host and l != url and any(w in l.lower() for w in words)]
                for link in list(dict.fromkeys(follow))[:2]:
                    media += visit(link, ext)[0][:2]
            own = '.'.join(urlparse(url).netloc.split('.')[-2:])
            for u, _poster in media:
                host = urlparse(u).netloc
                # other hosts on these pages are paid stock adverts with watermarks
                if host != own and not host.endswith('.' + own):
                    note = name + ': skipped files from ' + host
                    if u.startswith('http') and note not in WARNINGS:
                        WARNINGS.append(note)
                    continue
                if name == 'tenor_web':
                    u = re.sub(r'AAAA[A-Za-z0-9](?=/[^/]+\.gif)', 'AAAAC', u)  # full-size copy
                if u not in [c['url'] for c in found]:
                    # no poster: the check must see a real frame, watermark included
                    found.append(cand(name, kind, u, '', name, url))
            if found:
                break
    except PermissionError as e:
        _STATE['dead'].add(name)
        WARNINGS.append(name + ': ' + str(e))
    except Exception as e:  # noqa
        WARNINGS.append(name + ': ' + redact(e))
    return found[:6 if kind == 'meme' else 3]


def video_sites(q, count=2):
    """A few video sites per search, in rotation, for variety without long waits."""
    names = [n for n, (k, _) in SITES.items() if k == 'video' and n not in _STATE['dead']]
    lists = []
    for _ in range(min(count, len(names))):
        lists.append(search(names[_STATE['turn'] % len(names)], q))
        _STATE['turn'] += 1
    return lists
