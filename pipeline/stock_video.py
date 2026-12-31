"""Stock video: package JSON -> Gemini voice -> footage from free libraries (checked by Gemini vision) -> captions + music.

Run: python pipeline/stock_video.py jobs/stock.json    Result: output/video.mp4, output/report.json, output/credits.txt
A provider whose key is missing is skipped. Openverse, Wikimedia Commons and NASA need no key.
"""
import base64
import json
import math
import os
import re
import subprocess
import sys
import time
import wave
from pathlib import Path
from types import SimpleNamespace

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import music_picker  # noqa: E402
import render_hindi  # noqa: E402
from pipeline import align_forced, gemini, voice_patch  # noqa: E402

W, H, FPS = 1080, 1920, 30
MAX_SHOT = 4.5
OUT = ROOT / 'output'
TMP = ROOT / 'work' / 'stock'
UA = {'User-Agent': 'stock-video/1.0 (personal GitHub Actions project)'}
VISION_MODELS = ['gemini-3.5-flash-lite', 'gemini-3.1-flash-lite', 'gemini-2.5-flash']
SECRETS = ['PEXELS_API_KEY', 'PIXABAY_API_KEY', 'UNSPLASH_ACCESS_KEY', 'COVERR_API_KEY', 'KLIPY_API_KEY', 'FREESOUND_API_KEY']
ERRORS = []


def log(*a):
    print('[stock]', *a, flush=True)


def env(name):
    return os.environ.get(name, '').strip()


def note(where, err):
    """Keep a short error for the report, with any API key removed (some providers take the key in the address)."""
    msg = str(err)
    for n in SECRETS:
        if env(n):
            msg = msg.replace(env(n), '***')
    ERRORS.append(where + ': ' + msg[:200])
    log('warning:', ERRORS[-1])


def ff(*args):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + [str(a) for a in args], check=True)


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', str(path)],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next((s for s in d.get('streams', []) if s.get('width')), {})
    return v.get('width', 0), v.get('height', 0), float(d.get('format', {}).get('duration') or 0)


def get(url, params=None, headers=None):
    r = requests.get(url, params=params, headers={**UA, **(headers or {})}, timeout=40)
    r.raise_for_status()
    return r.json()


def cand(provider, kind, url, thumb, credit='', page=''):
    return {'provider': provider, 'kind': kind, 'url': url, 'thumb': thumb, 'credit': str(credit or ''), 'page': str(page or '')}


def best_file(files, key):
    """The smallest rendition that is at least 720 px on its short side, else the biggest one."""
    area = lambda f: (f.get('width') or 0) * (f.get('height') or 0)
    ok = [f for f in files if min(f.get('width') or 0, f.get('height') or 0) >= 720]
    return (min(ok, key=area) if ok else max(files, key=area))[key]


# ------------------------------------------------------------------ providers
def pexels_video(q):
    d = get('https://api.pexels.com/videos/search', {'query': q, 'per_page': 4, 'orientation': 'portrait'},
            {'Authorization': env('PEXELS_API_KEY')})
    for v in d.get('videos', []):
        files = [f for f in v.get('video_files', []) if f.get('file_type') == 'video/mp4' and f.get('width')]
        if files:
            yield cand('pexels', 'video', best_file(files, 'link'), v.get('image'), (v.get('user') or {}).get('name'), v.get('url'))


def pexels_photo(q):
    d = get('https://api.pexels.com/v1/search', {'query': q, 'per_page': 4, 'orientation': 'portrait'},
            {'Authorization': env('PEXELS_API_KEY')})
    for p in d.get('photos', []):
        yield cand('pexels', 'photo', p['src']['large2x'], p['src']['medium'], p.get('photographer'), p.get('url'))


def pixabay_video(q):
    d = get('https://pixabay.com/api/videos/', {'key': env('PIXABAY_API_KEY'), 'q': q[:100], 'per_page': 4, 'safesearch': 'true'})
    for h in d.get('hits', []):
        files = [f for f in h.get('videos', {}).values() if f.get('url')]
        if files:
            thumb = next((f.get('thumbnail') for f in files if f.get('thumbnail')), '')
            yield cand('pixabay', 'video', best_file(files, 'url'), thumb, h.get('user'), h.get('pageURL'))


def pixabay_photo(q):
    d = get('https://pixabay.com/api/', {'key': env('PIXABAY_API_KEY'), 'q': q[:100], 'per_page': 4, 'safesearch': 'true'})
    for h in d.get('hits', []):
        yield cand('pixabay', 'photo', h['largeImageURL'], h['webformatURL'], h.get('user'), h.get('pageURL'))


def coverr(q):
    d = get('https://api.coverr.co/videos', {'query': q, 'page_size': 4, 'urls': 'true'}, {'x-api-key': env('COVERR_API_KEY')})
    for v in d.get('hits', []):
        u = v.get('urls') or {}
        if u.get('mp4_download') or u.get('mp4'):
            yield cand('coverr', 'video', u.get('mp4_download') or u.get('mp4'), v.get('thumbnail') or v.get('poster'), 'Coverr')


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


def commons(q, kind):
    d = get('https://commons.wikimedia.org/w/api.php', {
        'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrlimit': 4,
        'gsrsearch': ('filetype:video ' if kind == 'video' else 'filetype:bitmap ') + q,
        'prop': 'imageinfo', 'iiprop': 'url|extmetadata', 'iiurlwidth': 1280})
    for p in sorted((d.get('query') or {}).get('pages', {}).values(), key=lambda x: x.get('index', 0)):
        i = (p.get('imageinfo') or [{}])[0]
        if not i.get('thumburl'):
            continue
        m = i.get('extmetadata') or {}
        who = re.sub('<[^>]+>', '', (m.get('Artist') or {}).get('value', '')).strip()
        lic = (m.get('LicenseShortName') or {}).get('value', '')
        yield cand('wikimedia', kind, i['url'] if kind == 'video' else i['thumburl'], i['thumburl'], who + ' (' + lic + ')',
                   i.get('descriptionurl'))


def wikimedia_video(q):
    return commons(q, 'video')


def wikimedia_photo(q):
    return commons(q, 'photo')


def nasa(q):
    d = get('https://images-api.nasa.gov/search', {'q': q, 'media_type': 'image', 'page_size': 4})
    for it in d.get('collection', {}).get('items', [])[:4]:
        links = it.get('links') or []
        if links:
            yield cand('nasa', 'photo', links[0]['href'].replace('~thumb', '~medium'), links[0]['href'], 'NASA')


def urls_in(node):
    if isinstance(node, str) and node.startswith('http'):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from urls_in(v)
    elif isinstance(node, list):
        for v in node:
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
        media = [u for u in urls if '.mp4' in u] or [u for u in urls if '.gif' in u]
        still = [u for u in urls if '.jpg' in u or '.png' in u or '.webp' in u]
        if media:
            yield cand('klipy', 'meme', media[0], (still or [u for u in urls if '.gif' in u] or media)[0], 'Klipy', it.get('title'))


# (function, key it needs)
PROVIDERS = {
    'video': [(pexels_video, 'PEXELS_API_KEY'), (pixabay_video, 'PIXABAY_API_KEY'), (coverr, 'COVERR_API_KEY'), (wikimedia_video, '')],
    'photo': [(pexels_photo, 'PEXELS_API_KEY'), (pixabay_photo, 'PIXABAY_API_KEY'), (unsplash, 'UNSPLASH_ACCESS_KEY'),
              (openverse, ''), (wikimedia_photo, ''), (nasa, '')],
    'meme': [(klipy, 'KLIPY_API_KEY')],
}


def search(q, kinds, used):
    """Up to 8 candidates for one query, taken in turn from every provider so one library does not fill the list."""
    lists = []
    for kind in kinds:
        for fn, key in PROVIDERS[kind]:
            if key and not env(key):
                continue
            try:
                lists.append([c for c in fn(q) if c['url'] not in used and c['thumb']][:3])
            except Exception as e:  # noqa
                note(fn.__name__, e)
    out = []
    for i in range(3):
        out += [l[i] for l in lists if i < len(l)]
    return out[:8]


# ------------------------------------------------------------------ Gemini
def gemini_call(models, body):
    last = ''
    for rnd in range(2):
        for model in models:
            for key in gemini.api_keys():
                try:
                    r = requests.post('https://generativelanguage.googleapis.com/v1beta/models/' + model + ':generateContent',
                                      headers={'x-goog-api-key': key}, json=body, timeout=300)
                except Exception as e:  # noqa
                    last = str(e)
                    continue
                if r.status_code == 200 and (r.json().get('candidates') or [{}])[0].get('content'):
                    return r.json()
                last = model + ' HTTP ' + str(r.status_code) + ' ' + r.text[:150]
                log(last)
                if r.status_code not in (429, 500, 503):
                    break
        time.sleep(20)
    raise RuntimeError('Gemini failed: ' + last)


def rank(narration, visual, cands, audience):
    """The candidates that fit the line, best first. [] = none fits."""
    parts, kept = [], []
    for c in cands:
        try:
            r = requests.get(c['thumb'], headers=UA, timeout=30)
            r.raise_for_status()
            data, mime = r.content, r.headers.get('content-type', '').split(';')[0]
            if mime == 'image/gif':
                (TMP / 't.gif').write_bytes(data)
                ff('-i', TMP / 't.gif', '-frames:v', 1, TMP / 't.jpg')
                data, mime = (TMP / 't.jpg').read_bytes(), 'image/jpeg'
            if mime not in ('image/jpeg', 'image/png', 'image/webp') or len(data) > 3000000:
                continue
        except Exception:  # noqa
            continue
        parts += [{'text': 'Candidate ' + str(len(kept)) + ':'},
                  {'inlineData': {'mimeType': mime, 'data': base64.b64encode(data).decode()}}]
        kept.append(c)
    if not kept:
        return []
    ask = ('Pick footage for one line of a vertical video.\nLine: ' + narration + '\nWanted picture: ' + visual +
           '\nAudience: ' + audience + '\nReject pictures that do not show what the line means, have watermarks or large text, '
           'or are low quality. Reply as JSON {"best": [candidate numbers, best first, only good ones]}.')
    try:
        j = gemini_call(VISION_MODELS, {'contents': [{'parts': [{'text': ask}] + parts}],
                                        'generationConfig': {'responseMimeType': 'application/json'}})
        best = gemini.extract_json(gemini.response_text(j))['best']
        return [kept[int(i)] for i in best if 0 <= int(i) < len(kept)]
    except Exception as e:  # noqa
        note('vision check (footage used unchecked)', e)
        return kept


def find_assets(scene, audience, used, want):
    typ = str(scene.get('type') or 'auto').lower()
    kinds = {'video': ['video'], 'image': ['photo'], 'meme': ['meme']}.get(typ, ['video', 'photo'])
    queries = scene.get('search') or []
    queries = [queries] if isinstance(queries, str) else queries
    visual = str(scene.get('visual') or ', '.join(queries))
    picks, fallback = [], None
    plans = [(q, kinds) for q in queries] + [(q, ['photo']) for q in queries if kinds != ['photo']]
    for q, k in plans:
        found = search(q, k, used | {p['url'] for p in picks})
        if not found:
            continue
        fallback = fallback or found[0]
        picks += rank(scene['narration'], visual, found, audience)
        if len(picks) >= want:
            break
    if not picks and fallback:
        note('scene', 'no good match, used the first search result for: ' + visual)
        picks = [fallback]
    return picks


def download(c, n):
    try:
        r = requests.get(c['url'], headers=UA, stream=True, timeout=60)
        r.raise_for_status()
        is_gif = 'gif' in r.headers.get('content-type', '')
        path = TMP / ('asset_' + str(n) + ('.gif' if is_gif else '.bin'))
        size = 0
        with open(path, 'wb') as fh:
            for chunk in r.iter_content(1 << 20):
                size += len(chunk)
                if size > 90 << 20:
                    raise RuntimeError('file over 90 MB')
                fh.write(chunk)
        if not probe(path)[0]:
            raise RuntimeError('not a picture or video')
        return path
    except Exception as e:  # noqa
        note('download ' + c['provider'], e)
        return None


# ------------------------------------------------------------------ render
def render_shot(path, kind, frames, out):
    enc = ['-an', '-frames:v', frames, '-r', FPS, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 19, '-pix_fmt', 'yuv420p', out]
    if path is None:
        return ff('-f', 'lavfi', '-i', f'color=c=0x101418:s={W}x{H}:r={FPS}', *enc)
    cover = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1'
    blur = (f'split[a][b];[a]{cover},boxblur=30:2[bg];[b]scale={W}:{H}:force_original_aspect_ratio=decrease,setsar=1[fg];'
            f'[bg][fg]overlay=(W-w)/2:(H-h)/2')
    w, h, _ = probe(path)
    layout = blur if kind == 'meme' or (kind == 'photo' and w > h * 1.1) else cover
    if kind == 'photo':
        vf = (layout + f',scale={W * 2}:{H * 2},zoompan=z=1+0.12*on/{frames}:x=iw/2-(iw/zoom/2):y=ih/2-(ih/zoom/2)'
              f':d={frames}:s={W}x{H}:fps={FPS}')
        return ff('-i', path, '-vf', vf, *enc)
    loop = ['-ignore_loop', 0] if path.suffix == '.gif' else ['-stream_loop', -1]
    ff(*loop, '-i', path, '-vf', layout + f',fps={FPS}', *enc)


def tts(text, style, out):
    """Uses render_hindi's Gemini call: the 3.x voice models take the style in its own field, so it is not read aloud."""
    nwords = len(text.split())
    last = ''
    for model in voice_patch.voice_payload()['gemini_models']:
        for _ in range(2):
            try:
                pcm = render_hindi.gemini_tts_audio(text, voice_patch.VOICE_NAME, model, style)
                secs = len(pcm) / 48000.0
                if not nwords * 0.18 <= secs <= nwords * 0.8 + 5:
                    raise RuntimeError('voice is %.1f s for %d words' % (secs, nwords))
                with wave.open(str(out), 'wb') as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(24000)
                    wf.writeframes(pcm)
                log('voice made with', model, round(secs, 1), 's')
                return
            except Exception as e:  # noqa
                last = str(e)
                log('voice try failed (' + model + '):', last[:160])
                time.sleep(6)
    raise RuntimeError('No voice: ' + last)


def word_times(words, dur, voice, lang):
    try:
        return align_forced.forced_words(words, dur, str(voice), language=lang, log=log)
    except Exception as e:  # noqa
        note('word timing estimated', e)
        total = float(sum(len(w) + 1 for w in words))
        t, out = 0.0, []
        for w in words:
            step = dur * (len(w) + 1) / total
            out.append((w, t, t + step))
            t += step
        return out


def captions(words, path):
    def ts(t):
        return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)
    head = ('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n'
            'Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\n'
            'Style: c,Noto Sans Devanagari,82,&H00FFFFFF,&H00000000,1,1,6,2,2,80,80,430\n\n[Events]\n'
            'Format: Layer,Start,End,Style,Text\n')
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in '.?!\u0964':
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    lines = []
    for i, g in enumerate(groups):
        end = groups[i + 1][0][1] if i + 1 < len(groups) else g[-1][2] + 0.4
        lines.append('Dialogue: 0,' + ts(g[0][1]) + ',' + ts(end) + ',c,' + ' '.join(x[0] for x in g))
    path.write_text(head + '\n'.join(lines) + '\n', encoding='utf-8')


def add_sfx(voice, scenes, starts):
    if not env('FREESOUND_API_KEY'):
        return voice
    inputs, chains, labels = [], [], ''
    for s, start in zip(scenes, starts):
        if not s.get('sfx'):
            continue
        try:
            d = get('https://freesound.org/apiv2/search/text/',
                    {'query': s['sfx'], 'fields': 'username,license,previews', 'filter': 'duration:[0 TO 3]'},
                    {'Authorization': 'Token ' + env('FREESOUND_API_KEY')})
            hit = d['results'][0]
            path = TMP / ('sfx_' + str(len(inputs)) + '.mp3')
            path.write_bytes(requests.get(hit['previews']['preview-hq-mp3'], timeout=60).content)
        except Exception as e:  # noqa
            note('sfx', e)
            continue
        inputs.append(path)
        n = len(inputs)
        chains.append(f'[{n}:a]volume=0.35,adelay={int(start * 1000)}:all=1[s{n}]')
        labels += f'[s{n}]'
    if not inputs:
        return voice
    out = TMP / 'voice_sfx.wav'
    args = ['-i', voice]
    for p in inputs:
        args += ['-i', p]
    ff(*args, '-filter_complex', ';'.join(chains) + f';[0:a]{labels}amix=inputs={len(inputs) + 1}:duration=first:normalize=0[a]',
       '-map', '[a]', out)
    return out


def main():
    pkg = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    scenes = [s for s in pkg['scenes'] if str(s.get('narration', '')).strip()]
    audience = pkg.get('audience') or ('Indian viewers. When people or homes are shown, prefer clearly Indian people and Indian places; '
                                       'reject clearly non-Indian faces when a person is the main subject.')
    OUT.mkdir(exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)

    words = [w for s in scenes for w in s['narration'].split()]
    voice = TMP / 'voice.wav'
    tts(' '.join(words), voice_patch.style_for(pkg.get('voice_style')), voice)
    dur = probe(voice)[2]
    total = dur + 0.6
    lang = 'hi' if re.search('[\u0900-\u097f]', ' '.join(words)) else 'en'
    timed = word_times(words, dur, voice, lang)

    starts, i = [], 0
    for n, s in enumerate(scenes):
        starts.append(0.0 if n == 0 else max(starts[-1], timed[i][1] - 0.1))
        i += len(s['narration'].split())
    ends = starts[1:] + [total]

    used, report, shots, count = set(), [], [], 0
    for n, s in enumerate(scenes):
        length = ends[n] - starts[n]
        want = max(1, math.ceil(length / MAX_SHOT))
        got = []
        for c in find_assets(s, audience, used, want):
            used.add(c['url'])
            count += 1
            path = download(c, count)
            if path:
                got.append((path, c))
            if len(got) == want:
                break
        got = got or [(None, None)]
        first = round(starts[n] * FPS)
        span = round(ends[n] * FPS) - first
        for k, (path, c) in enumerate(got):
            frames = span * (k + 1) // len(got) - span * k // len(got)
            if frames < 1:
                continue
            shot = TMP / ('shot_%03d.mp4' % len(shots))
            try:
                render_shot(path, c['kind'] if c else '', frames, shot)
            except Exception as e:  # noqa
                note('render scene ' + str(n + 1), e)
                render_shot(None, '', frames, shot)
            shots.append(shot)
        report.append({'scene': n + 1, 'seconds': round(length, 2), 'narration': s['narration'], 'assets': [c for _, c in got if c]})
        log('scene', n + 1, 'done:', [c['provider'] + '/' + c['kind'] for _, c in got if c] or 'NO FOOTAGE')

    (TMP / 'list.txt').write_text(''.join("file '" + str(p) + "'\n" for p in shots))
    ff('-f', 'concat', '-safe', 0, '-i', TMP / 'list.txt', '-c', 'copy', TMP / 'silent.mp4')

    os.environ['PACKAGE'] = json.dumps(pkg, ensure_ascii=False)
    mixer = SimpleNamespace(HERE=str(ROOT), log=log)
    music_picker.install(mixer)
    music, song = mixer.pick_music(pkg.get('mood')) if pkg.get('bgm', True) else (None, '')
    mixed = TMP / 'mixed.wav'
    mixer.mix_audio(str(add_sfx(voice, scenes, starts)), music, total, str(mixed))

    captions(timed, TMP / 'captions.ass')
    ff('-i', TMP / 'silent.mp4', '-i', mixed, '-vf', f"ass={TMP / 'captions.ass'}:fontsdir=/usr/share/fonts/truetype/noto",
       '-c:v', 'libx264', '-preset', 'medium', '-crf', 20, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest',
       '-movflags', '+faststart', OUT / 'video.mp4')

    (OUT / 'report.json').write_text(json.dumps({'title': pkg.get('title'), 'seconds': round(total, 1), 'song': song,
                                                'scenes': report, 'warnings': ERRORS}, ensure_ascii=False, indent=2), encoding='utf-8')
    lines = sorted({(a['provider'] + ': ' + a['credit'] + ' ' + a['page']).strip() for r in report for a in r['assets']})
    (OUT / 'credits.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    log('video ready:', OUT / 'video.mp4', round(total, 1), 's,', len(shots), 'shots,', len(ERRORS), 'warnings')


if __name__ == '__main__':
    main()
