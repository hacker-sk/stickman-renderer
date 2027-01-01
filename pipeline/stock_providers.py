"""Asset libraries with an API (or plain web address). A function takes search text and yields candidates.
A library whose key is missing is skipped."""
import os
import re
from pathlib import Path
from urllib.parse import quote

import requests

UA = {'User-Agent': 'stock-video/2.0 (personal project; https://github.com/hacker-sk/stickman-renderer)'}
SECRETS = ['PEXELS_API_KEY', 'PIXABAY_API_KEY', 'COVERR_API_KEY', 'UNSPLASH_ACCESS_KEY', 'KLIPY_API_KEY', 'GIPHY_API_KEY',
           'HUMOR_API_KEY', 'FREESOUND_API_KEY', 'JAMENDO_CLIENT_ID', 'SMITHSONIAN_API_KEY', 'EUROPEANA_API_KEY',
           'DVIDS_API_KEY', 'XENO_CANTO_API_KEY', 'POLY_PIZZA_KEY']
MINE = Path(__file__).resolve().parents[1] / 'my_assets'


ORIENT = 'landscape'  # set by the director from the package


def env(name):
    return os.environ.get(name, '').strip()


def redact(msg):
    msg = str(msg)
    for n in SECRETS:
        if env(n):
            msg = msg.replace(env(n), '***')
    return msg[:180]


def get(url, params=None, headers=None):
    r = requests.get(url, params=params, headers={**UA, **(headers or {})}, timeout=30)
    r.raise_for_status()
    return r.json()


def cand(provider, kind, url, thumb='', credit='', page=''):
    return {'provider': provider, 'kind': kind, 'url': url, 'thumb': thumb or '', 'credit': str(credit or ''), 'page': str(page or '')}


def best_file(files, key):
    area = lambda f: (f.get('width') or 0) * (f.get('height') or 0)
    ok = [f for f in files if min(f.get('width') or 0, f.get('height') or 0) >= 720]
    return (min(ok, key=area) if ok else max(files, key=area))[key]


def mine(folder, q):
    """Files the owner put in my_assets/, matched by the words in their names."""
    words = {w for w in re.findall(r'\w+', q.lower()) if len(w) > 2}
    hits = []
    for f in sorted((MINE / folder).glob('*')):
        if f.is_file() and not f.name.startswith('.') and f.suffix.lower() != '.md':
            n = len(words & set(re.findall(r'\w+', f.stem.lower().replace('_', ' '))))
            if n >= min(2, len(words)):
                hits.append((n, f))
    kind = {'video': 'video', 'image': 'photo', 'meme': 'meme', 'sfx': 'audio'}[folder]
    return [cand('my_assets', kind, str(f), '', 'own file ' + f.name) for _, f in sorted(hits, key=lambda h: -h[0])[:4]]


# ---------------------------------------------------------------- video
def pexels_video(q):
    d = get('https://api.pexels.com/videos/search', {'query': q, 'per_page': 4, 'orientation': ORIENT},
            {'Authorization': env('PEXELS_API_KEY')})
    for v in d.get('videos', []):
        files = [f for f in v.get('video_files', []) if f.get('file_type') == 'video/mp4' and f.get('width')]
        if files:
            yield cand('pexels', 'video', best_file(files, 'link'), v.get('image'), (v.get('user') or {}).get('name'), v.get('url'))


def pixabay_video(q):
    d = get('https://pixabay.com/api/videos/', {'key': env('PIXABAY_API_KEY'), 'q': q[:100], 'per_page': 4, 'safesearch': 'true'})
    for h in d.get('hits', []):
        files = [f for f in h.get('videos', {}).values() if f.get('url')]
        if files:
            thumb = next((f.get('thumbnail') for f in files if f.get('thumbnail')), '')
            yield cand('pixabay', 'video', best_file(files, 'url'), thumb, h.get('user'), h.get('pageURL'))


def coverr(q):
    d = get('https://api.coverr.co/videos', {'query': q, 'page_size': 4, 'urls': 'true'}, {'x-api-key': env('COVERR_API_KEY')})
    for v in d.get('hits', []):
        u = v.get('urls') or {}
        url = u.get('mp4_download') or u.get('mp4')
        if url:
            yield cand('coverr', 'video', url, v.get('thumbnail') or v.get('poster'), 'Coverr')


def commons(q, kind):
    d = get('https://commons.wikimedia.org/w/api.php', {
        'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrlimit': 4,
        'gsrsearch': ('filetype:video ' if kind == 'video' else 'filetype:bitmap ') + q,
        'prop': 'imageinfo', 'iiprop': 'url|mime|extmetadata', 'iiurlwidth': 1280})
    for p in sorted((d.get('query') or {}).get('pages', {}).values(), key=lambda x: x.get('index', 0)):
        i = (p.get('imageinfo') or [{}])[0]
        if not i.get('thumburl') or (kind == 'video' and i['url'].split('?')[0].endswith(('.ogg', '.oga'))):
            continue
        m = i.get('extmetadata') or {}
        who = re.sub('<[^>]+>', '', (m.get('Artist') or {}).get('value', '')).strip()
        lic = (m.get('LicenseShortName') or {}).get('value', '')
        yield cand('wikimedia', kind, i['url'] if kind == 'video' else i['thumburl'], i['thumburl'], who + ' (' + lic + ')',
                   i.get('descriptionurl'))


def wikimedia_video(q):
    return commons(q, 'video')


def archive_video(q):
    d = get('https://archive.org/advancedsearch.php', {'q': 'title:(' + q + ') AND mediatype:movies', 'fl[]': 'identifier',
                                                       'rows': 3, 'output': 'json'})
    for doc in d['response']['docs']:
        ident = doc['identifier']
        files = [f for f in get('https://archive.org/metadata/' + ident).get('files', [])
                 if f.get('name', '').lower().endswith('.mp4') and 0 < float(f.get('size') or 0) < 80 << 20]
        if files:
            f = min(files, key=lambda x: float(x['size']))
            yield cand('internet_archive', 'video', 'https://archive.org/download/' + ident + '/' + quote(f['name']),
                       'https://archive.org/services/img/' + ident, ident, 'https://archive.org/details/' + ident)


def nasa_video(q):
    d = get('https://images-api.nasa.gov/search', {'q': q, 'media_type': 'video', 'page_size': 3})
    for it in d['collection']['items'][:3]:
        nid = it['data'][0]['nasa_id']
        hrefs = [x['href'] for x in get('https://images-api.nasa.gov/asset/' + quote(nid))['collection']['items']]
        for tag in ('~medium.mp4', '~small.mp4', '~mobile.mp4'):
            hit = next((h for h in hrefs if h.endswith(tag)), None)
            if hit:
                yield cand('nasa', 'video', hit.replace('http://', 'https://').replace(' ', '%20'),
                           (it.get('links') or [{}])[0].get('href', '').replace(' ', '%20'), 'NASA')
                break


def dvids_video(q):
    d = get('https://api.dvidshub.net/search', {'api_key': env('DVIDS_API_KEY'), 'q': q, 'type[]': 'video', 'max_results': 3})
    for it in d.get('results', []):
        a = get('https://api.dvidshub.net/asset', {'api_key': env('DVIDS_API_KEY'), 'id': it['id']}).get('results') or {}
        files = [f for f in a.get('files', []) if f.get('src', '').endswith('.mp4')]
        if files:
            yield cand('dvids', 'video', best_file(files, 'src'), it.get('thumbnail'), 'DVIDS', it.get('url'))


# ---------------------------------------------------------------- photos, artwork
def pexels_photo(q):
    d = get('https://api.pexels.com/v1/search', {'query': q, 'per_page': 4, 'orientation': ORIENT},
            {'Authorization': env('PEXELS_API_KEY')})
    for p in d.get('photos', []):
        yield cand('pexels', 'photo', p['src']['large2x'], p['src']['medium'], p.get('photographer'), p.get('url'))


def pixabay_photo(q):
    d = get('https://pixabay.com/api/', {'key': env('PIXABAY_API_KEY'), 'q': q[:100], 'per_page': 4, 'safesearch': 'true'})
    for h in d.get('hits', []):
        yield cand('pixabay', 'photo', h['largeImageURL'], h['webformatURL'], h.get('user'), h.get('pageURL'))


def unsplash(q):
    d = get('https://api.unsplash.com/search/photos', {'query': q, 'per_page': 4},
            {'Authorization': 'Client-ID ' + env('UNSPLASH_ACCESS_KEY')})
    for p in d.get('results', []):
        yield cand('unsplash', 'photo', p['urls']['regular'], p['urls']['small'], p['user'].get('name'), p['links'].get('html'))


def openverse(q):
    d = get('https://api.openverse.org/v1/images/', {'q': q, 'page_size': 5})
    for p in d.get('results', []):
        yield cand('openverse', 'photo', p['url'], p.get('thumbnail') or p['url'],
                   str(p.get('creator') or '') + ' (' + str(p.get('license') or '') + ')', p.get('foreign_landing_url'))


def wikimedia_photo(q):
    return commons(q, 'photo')


def nasa_photo(q):
    d = get('https://images-api.nasa.gov/search', {'q': q, 'media_type': 'image', 'page_size': 4})
    for it in d['collection']['items'][:4]:
        links = it.get('links') or []
        if links:
            href = links[0]['href'].replace(' ', '%20')
            yield cand('nasa', 'photo', href.replace('~thumb', '~medium'), href, 'NASA')


def met(q):
    base = 'https://collectionapi.metmuseum.org/public/collection/v1/'
    for oid in (get(base + 'search', {'q': q, 'hasImages': 'true'}).get('objectIDs') or [])[:4]:
        o = get(base + 'objects/' + str(oid))
        if o.get('primaryImageSmall'):
            yield cand('met', 'photo', o['primaryImageSmall'], o['primaryImageSmall'], o.get('title'), o.get('objectURL'))


def cleveland(q):
    d = get('https://openaccess-api.clevelandart.org/api/artworks/', {'q': q, 'has_image': 1, 'limit': 4})
    for a in d.get('data', []):
        u = ((a.get('images') or {}).get('web') or {}).get('url')
        if u:
            yield cand('cleveland', 'photo', u, u, a.get('title'), a.get('url'))


def artic(q):
    d = get('https://api.artic.edu/api/v1/artworks/search', {'q': q, 'limit': 4, 'fields': 'title,image_id'})
    for a in d.get('data', []):
        if a.get('image_id'):
            u = 'https://www.artic.edu/iiif/2/' + a['image_id'] + '/full/843,/0/default.jpg'
            yield cand('art_institute', 'photo', u, u, a.get('title'))


def loc(q):
    d = get('https://www.loc.gov/photos/', {'q': q, 'fo': 'json', 'c': 4})
    for a in d.get('results', []):
        urls = [u if u.startswith('http') else 'https:' + u for u in a.get('image_url') or []]
        if urls:
            yield cand('library_of_congress', 'photo', urls[-1].split('#')[0], urls[0], a.get('title'), a.get('url'))


def europeana(q):
    d = get('https://api.europeana.eu/record/v2/search.json', {'wskey': env('EUROPEANA_API_KEY'), 'query': q, 'media': 'true',
                                                             'qf': 'TYPE:IMAGE', 'rows': 4})
    for a in d.get('items', []):
        u = (a.get('edmIsShownBy') or [''])[0]
        if u:
            yield cand('europeana', 'photo', u, (a.get('edmPreview') or [u])[0], (a.get('title') or [''])[0], a.get('guid'))


def smithsonian(q):
    d = get('https://api.si.edu/openaccess/api/v1.0/search', {'q': q + ' AND online_media_type:"Images"', 'rows': 4,
                                                             'api_key': env('SMITHSONIAN_API_KEY')})
    for row in d.get('response', {}).get('rows', []):
        media = ((row.get('content', {}).get('descriptiveNonRepeating') or {}).get('online_media') or {}).get('media') or []
        if media and media[0].get('content'):
            yield cand('smithsonian', 'photo', media[0]['content'], media[0].get('thumbnail'), row.get('title'))


def pixabay_art(q):
    for kind in ('illustration', 'vector'):
        d = get('https://pixabay.com/api/', {'key': env('PIXABAY_API_KEY'), 'q': q[:100], 'per_page': 3,
                                             'image_type': kind, 'safesearch': 'true'})
        for h in d.get('hits', [])[:2]:
            yield cand('pixabay', 'photo', h['largeImageURL'], h['webformatURL'], h.get('user'), h.get('pageURL'))


# ---------------------------------------------------------------- memes, GIFs
def urls_in(node):
    if isinstance(node, str) and node.startswith('http'):
        yield node
    elif isinstance(node, (dict, list)):
        for v in (node.values() if isinstance(node, dict) else node):
            yield from urls_in(v)


def klipy(q):
    d = get('https://api.klipy.com/api/v1/' + env('KLIPY_API_KEY') + '/gifs/search', {'q': q, 'per_page': 8, 'customer_id': 'stock'})
    items = d.get('data')
    if isinstance(items, dict):
        items = items.get('data')
    for it in items or []:
        if it.get('type') == 'ad':
            continue
        files = it.get('file') or it.get('files') or {}
        urls = list(urls_in(files.get('hd') or files.get('md') or files))
        media = [u for u in urls if '.gif' in u] or [u for u in urls if '.mp4' in u]
        still = [u for u in urls if '.jpg' in u or '.png' in u]
        if media:
            yield cand('klipy', 'meme', media[0], (still or media)[0], 'Klipy', it.get('title'))


def giphy(q):
    d = get('https://api.giphy.com/v1/gifs/search', {'api_key': env('GIPHY_API_KEY'), 'q': q, 'limit': 5, 'rating': 'pg-13'})
    for g in d.get('data', []):
        im = g.get('images') or {}
        if im.get('original', {}).get('url'):
            yield cand('giphy', 'meme', im['original']['url'], (im.get('original_still') or {}).get('url'), 'GIPHY', g.get('url'))


def humor_api(q):
    d = get('https://api.humorapi.com/memes/search', {'api-key': env('HUMOR_API_KEY'), 'keywords': q, 'number': 4})
    for m in d.get('memes', []):
        yield cand('humor_api', 'meme', m['url'], m['url'], 'Humor API')


def reddit_meme(sub):
    for m in get('https://meme-api.com/gimme/' + quote(sub or 'memes') + '/10').get('memes', []):
        if not m.get('nsfw') and not m.get('spoiler'):
            yield cand('meme_api', 'meme', m['url'], (m.get('preview') or [m['url']])[-1], m.get('author'), m.get('postLink'))


def memegen(template, lines):
    def esc(s):
        s = s.replace('_', '__').replace('-', '--').replace(' ', '_')
        for a, b in (('?', '~q'), ('&', '~a'), ('%', '~p'), ('#', '~h'), ('/', '~s')):
            s = s.replace(a, b)
        return quote(s or '_', safe='~_-')
    u = 'https://api.memegen.link/images/' + quote(template or 'fine') + '/' + '/'.join(esc(x) for x in lines) + '.png'
    return cand('memegen', 'meme', u, u, 'memegen.link')


# ---------------------------------------------------------------- graphics
def emoji(char):
    code = '_'.join('%x' % ord(c) for c in char if ord(c) != 0xfe0f)
    u = 'https://fonts.gstatic.com/s/e/notoemoji/latest/' + code + '/512.gif'
    return cand('noto_emoji', 'meme', u, u, 'Google Noto Emoji (CC BY 4.0)')


def iconify(q):
    d = get('https://api.iconify.design/search', {'query': q, 'limit': 32, 'prefixes': 'noto,fluent-emoji-flat,twemoji,openmoji'})
    for name in d.get('icons', [])[:3]:
        pre, ic = name.split(':', 1)
        u = 'https://api.iconify.design/' + pre + '/' + ic + '.svg?height=600'
        yield cand('iconify', 'icon', u, '', name)


# ---------------------------------------------------------------- audio
def freesound(q):
    d = get('https://freesound.org/apiv2/search/text/', {'query': q, 'fields': 'username,previews', 'filter': 'duration:[0 TO 6]'},
            {'Authorization': 'Token ' + env('FREESOUND_API_KEY')})
    for h in d.get('results', [])[:3]:
        yield cand('freesound', 'audio', h['previews']['preview-hq-mp3'], '', h.get('username'))


def myinstants(q):
    r = requests.get('https://www.myinstants.com/en/search/', params={'name': q}, headers=UA, timeout=30)
    r.raise_for_status()
    for path in re.findall(r"play\('(/media/sounds/[^']+)'", r.text)[:3]:
        yield cand('myinstants', 'audio', 'https://www.myinstants.com' + path, '', 'Myinstants')


def openverse_audio(q):
    d = get('https://api.openverse.org/v1/audio/', {'q': q, 'page_size': 8})
    for a in [x for x in d.get('results', []) if 0 < (x.get('duration') or 0) <= 8000][:3]:
        yield cand('openverse_audio', 'audio', a['url'], '', a.get('creator'))


def xeno_canto(q):
    d = get('https://xeno-canto.org/api/3/recordings', {'query': 'en:"' + q + '"', 'key': env('XENO_CANTO_API_KEY'), 'per_page': 50})
    for a in d.get('recordings', [])[:3]:
        yield cand('xeno_canto', 'audio', a['file'], '', a.get('rec'))


def jamendo_music(q):
    d = get('https://api.jamendo.com/v3.0/tracks/', {'client_id': env('JAMENDO_CLIENT_ID'), 'search': q, 'limit': 4, 'format': 'json'})
    for t in d.get('results', []):
        u = t.get('audiodownload') or t.get('audio')
        if u:
            yield cand('jamendo', 'audio', u, '', t.get('artist_name'))


def openverse_music(q):
    d = get('https://api.openverse.org/v1/audio/', {'q': q, 'category': 'music', 'page_size': 5})
    for a in d.get('results', []):
        if (a.get('duration') or 0) > 30000:
            yield cand('openverse_music', 'audio', a['url'], '', a.get('creator'))


# (function, key it needs)
LIBS = {
    'video': [(pexels_video, 'PEXELS_API_KEY'), (pixabay_video, 'PIXABAY_API_KEY'), (coverr, 'COVERR_API_KEY'), (wikimedia_video, '')],
    'photo': [(pexels_photo, 'PEXELS_API_KEY'), (pixabay_photo, 'PIXABAY_API_KEY'), (unsplash, 'UNSPLASH_ACCESS_KEY'),
              (openverse, ''), (wikimedia_photo, '')],
    'art': [(pixabay_art, 'PIXABAY_API_KEY'), (met, ''), (cleveland, ''), (artic, ''), (smithsonian, 'SMITHSONIAN_API_KEY'), (europeana, 'EUROPEANA_API_KEY')],
    'archive': [(archive_video, ''), (loc, ''), (wikimedia_video, ''), (dvids_video, 'DVIDS_API_KEY'), (wikimedia_photo, '')],
    'space': [(nasa_video, ''), (nasa_photo, '')],
    'meme': [(klipy, 'KLIPY_API_KEY'), (giphy, 'GIPHY_API_KEY'), (humor_api, 'HUMOR_API_KEY')],
    'sfx': [(myinstants, ''), (freesound, 'FREESOUND_API_KEY'), (openverse_audio, ''), (xeno_canto, 'XENO_CANTO_API_KEY')],
    'music': [(jamendo_music, 'JAMENDO_CLIENT_ID'), (openverse_music, '')],
}
