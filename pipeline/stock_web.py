"""Sites whose free files are downloaded from their web pages: open the search page in a hidden browser, clear cookie
banners and pop-ups, block adverts, and take the site's own media files (or press its Download button).
No logins. A CAPTCHA or "are you human" check is never worked around: that site is left alone for the rest of the run,
as is any page its robots.txt asks programs not to open."""
import re
import tempfile
from pathlib import Path
from urllib.parse import quote, urlparse
from urllib.robotparser import RobotFileParser

import requests

from pipeline.stock_providers import UA, cand, redact

# name: (kind, search page, extra hosts that serve the site's own files)
SITES = {
    'mixkit': ('video', 'https://mixkit.co/free-stock-video/{slug}/', ()),
    'coverr_web': ('video', 'https://coverr.co/s?q={q}', ()),
    'dareful': ('video', 'https://dareful.com/?s={q}', ()),
    'videezy': ('video', 'https://www.videezy.com/free-video/{slug}', ()),
    'vidsplay': ('video', 'https://www.vidsplay.com/?s={q}', ()),
    'life_of_vids': ('video', 'https://www.lifeofvids.com/?s={q}', ()),
    'beachfront': ('video', 'https://www.beachfrontbroll.com/search?q={q}', ()),
    'isorepublic': ('video', 'https://isorepublic.com/?s={q}&post_type=videos', ()),
    'splitshire': ('video', 'https://www.splitshire.com/?s={q}', ()),
    'mixkit_sfx': ('audio', 'https://mixkit.co/free-sound-effects/{slug}/', ()),
    'soundbible': ('audio', 'https://soundbible.com/tags-{slug}.html', ()),
    'orange_sounds': ('audio', 'https://orangefreesounds.com/?s={q}', ()),
    'sounddino': ('audio', 'https://sounddino.com/en/search/?s={q}', ()),
    'sounds_library': ('audio', 'https://www.freesoundslibrary.com/?s={q}', ()),
    'tenor_web': ('meme', 'https://tenor.com/search/{slug}-gifs', ()),  # no API since June 2026
    'gifer': ('meme', 'https://gifer.com/en/gifs/{slug}', ()),
}
EXT = {'video': 'mp4|webm', 'audio': 'mp3|wav|ogg', 'meme': 'gif'}
ADVERTS = ('doubleclick.net', 'googlesyndication.com', 'googleadservices.com', 'adservice.google', 'amazon-adsystem.com',
           'adnxs.com', 'taboola.com', 'outbrain.com', 'popads.net', 'propellerads', 'adsterra', 'carbonads', 'buysellads',
           'envatousercontent.com', 'ak.picdn.net', 'shutterstock.com', 'istockphoto.com', 'storyblocks.com')
BANNER = re.compile(r'^\s*(reject( all)?|decline( all)?|(only )?necessary( cookies)?( only)?|accept( all)?( cookies)?|allow( all)?( cookies)?|'
                    r'(i )?agree|consent|got it|ok(ay)?|close|dismiss|no,? thanks|not now|maybe later|skip( ad)?|\u00d7|x)\s*$', re.I)
CHECK_TITLES = ('just a moment', 'captcha', 'attention required', 'access denied', 'are you a robot', 'verify you are')

HARVEST = """(ext) => {
  const re = new RegExp('\\\\.(' + ext + ')(\\\\?|$)', 'i'), out = [], links = [];
  for (const el of document.querySelectorAll('*')) {
    for (const a of el.attributes) {
      if (re.test(a.value)) out.push(new URL(a.value, location.href).href);
    }
    if (el.tagName === 'A' && el.href) links.push(el.href);
  }
  return [out, links];
}"""

OVERLAYS = """() => {
  for (const el of document.querySelectorAll('body *')) {
    const s = getComputedStyle(el), r = el.getBoundingClientRect();
    if ((s.position === 'fixed' || s.position === 'sticky') && r.width * r.height > innerWidth * innerHeight * 0.4) el.remove();
  }
  document.documentElement.style.overflow = document.body.style.overflow = 'auto';
}"""

_STATE = {'pw': None, 'browser': None, 'page': None, 'dead': set(), 'turn': {}, 'fails': {}, 'robots': {}}
WARNINGS = []


def warn(text):
    if text not in WARNINGS:
        WARNINGS.append(text)


def browser():
    if _STATE['browser'] is None:
        from playwright.sync_api import sync_playwright
        _STATE['pw'] = sync_playwright().start()
        _STATE['browser'] = _STATE['pw'].chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    return _STATE['browser']


def route(r):
    host = urlparse(r.request.url).netloc
    if any(a in host for a in ADVERTS):
        return r.abort()
    return r.continue_()


def page():
    if _STATE['page'] is None:
        context = browser().new_context(viewport={'width': 1280, 'height': 900}, accept_downloads=True)
        context.route('**/*', route)
        p = context.new_page()
        context.on('page', lambda other: other.close() if other != p else None)  # pop-up tabs
        p.on('dialog', lambda d: d.dismiss())
        _STATE['page'] = p
    return _STATE['page']


def close():
    if _STATE['browser']:
        _STATE['browser'].close()
        _STATE['pw'].stop()
        _STATE.update(pw=None, browser=None, page=None)


def allowed(url):
    """Does the site's robots.txt let a program open this page?"""
    u = urlparse(url)
    if u.netloc not in _STATE['robots']:
        rules = RobotFileParser()
        try:
            r = requests.get(u.scheme + '://' + u.netloc + '/robots.txt', headers=UA, timeout=15)
            rules.parse(r.text.splitlines() if r.status_code == 200 else [])
        except Exception:  # noqa
            rules.parse([])
        _STATE['robots'][u.netloc] = rules
    return _STATE['robots'][u.netloc].can_fetch(UA['User-Agent'], url)


def clear_popups(p):
    for _ in range(2):
        clicked = False
        for role in ('button', 'link'):
            try:
                found = p.get_by_role(role, name=BANNER)
                for i in range(min(found.count(), 3)):
                    if found.nth(i).is_visible():
                        found.nth(i).click(timeout=1500, no_wait_after=True)
                        clicked = True
                        break
            except Exception:  # noqa
                pass
        if not clicked:
            break
        p.wait_for_timeout(400)
    try:
        p.keyboard.press('Escape')
        p.evaluate(OVERLAYS)
    except Exception:  # noqa
        pass


def blocked(p, resp):
    title = p.title().lower()
    return (resp is not None and resp.status in (401, 403, 429, 503)) or any(t in title for t in CHECK_TITLES)


def visit(url, ext):
    """(media files on the page, links on the page)"""
    if not allowed(url):
        raise PermissionError('robots.txt asks programs not to open this page')
    p = page()
    seen = []
    pattern = re.compile(r'\.(' + ext + r')(\?|$)', re.I)
    listen = lambda r: seen.append(r.url) if pattern.search(r.url) else None
    p.on('response', listen)
    try:
        resp = p.goto(url, timeout=25000, wait_until='domcontentloaded')
        p.wait_for_timeout(1200)
        if blocked(p, resp):
            raise PermissionError('site asks for a human check')
        clear_popups(p)
        for _ in range(3):  # lazy-loaded results
            p.mouse.wheel(0, 1600)
            p.wait_for_timeout(600)
        media, links = p.evaluate(HARVEST, ext)
        return list(dict.fromkeys(media + seen)), links
    finally:
        p.remove_listener('response', listen)


def press_download(url, ext):
    """On a file's own page, press Download and keep what arrives. Returns a local path or ''."""
    p = page()
    try:
        for role in ('link', 'button'):
            found = p.get_by_role(role, name=re.compile('download', re.I))
            for i in range(min(found.count(), 2)):
                if not found.nth(i).is_visible():
                    continue
                with p.expect_download(timeout=8000) as info:
                    found.nth(i).click(timeout=3000)
                d = info.value
                suffix = Path(d.suggested_filename).suffix.lower()
                if re.fullmatch(r'\.(' + ext + ')', suffix):
                    out = Path(tempfile.mkdtemp(prefix='dl_')) / ('file' + suffix)
                    d.save_as(out)
                    return str(out)
    except Exception:  # noqa
        pass
    return ''


def own_files(name, media, url):
    """Only the site's own files: other hosts on these pages are adverts (paid stock with watermarks)."""
    own = ['.'.join(urlparse(url).netloc.split('.')[-2:])] + list(SITES[name][2])
    out = []
    for u in media:
        host = urlparse(u).netloc
        if not u.startswith('http'):
            continue
        if not any(host == o or host.endswith('.' + o) for o in own):
            warn(name + ': skipped files from ' + host)
            continue
        if name == 'tenor_web':
            u = re.sub(r'AAAA[A-Za-z0-9](?=/[^/]+\.gif)', 'AAAAC', u)  # full-size copy
        if re.search(r'logo|sprite|spinner|placeholder|avatar|loading', u, re.I):
            continue
        if u not in out:
            out.append(u)
    return out


def search(name, q):
    kind, template, _ = SITES[name]
    if name in _STATE['dead']:
        return []
    ext, limit = EXT[kind], 6 if kind == 'meme' else 3
    words = re.sub(r'[^\w\s-]', ' ', q.lower()).split()
    if not words:
        return []
    # fall back from the whole phrase to its last two words, then its last word
    tries = list(dict.fromkeys([' '.join(words), ' '.join(words[-2:]), words[-1]]))
    try:
        for text in tries:
            url = template.format(slug=quote('-'.join(text.split())), q=quote(text))
            media, links = visit(url, ext)
            files = own_files(name, media, url)
            if not files:
                host = urlparse(url).netloc
                follow = [l for l in links if urlparse(l).netloc == host and l.split('#')[0] != url
                          and any(w in urlparse(l).path.lower() for w in words if len(w) > 2)]
                for link in list(dict.fromkeys(follow))[:3]:
                    got = own_files(name, visit(link, ext)[0], url)
                    if not got and kind != 'meme':
                        saved = press_download(link, ext)
                        got = [saved] if saved else []
                    files += got[:1]
                    if len(files) >= 2:
                        break
            if files:
                _STATE['fails'][name] = 0
                # no poster picture: the check must see a real frame, watermark included
                return [cand(name, kind, u, '', name, url) for u in files[:limit]]
    except PermissionError as e:
        _STATE['dead'].add(name)
        warn(name + ': ' + str(e))
    except Exception as e:  # noqa
        _STATE['fails'][name] = _STATE['fails'].get(name, 0) + 1
        if _STATE['fails'][name] >= 2:
            _STATE['dead'].add(name)
        warn(name + ': ' + redact(e).split('\n')[0])
    return []


def several(kind, q, want=6, tries=4):
    """Ask sites of one kind in turn until there is enough to choose from."""
    names = [n for n, (k, _, _) in SITES.items() if k == kind and n not in _STATE['dead']]
    lists, have = [], 0
    for _ in range(min(tries, len(names))):
        turn = _STATE['turn'].get(kind, 0)
        _STATE['turn'][kind] = turn + 1
        found = search(names[turn % len(names)], q)
        if found:
            lists.append(found)
            have += len(found)
        if have >= want:
            break
    return lists
