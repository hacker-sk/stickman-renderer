"""Which sources work right now? Tries every keyed library, every download-page site and one 3D render.
Run: python pipeline/stock_probe.py  ->  output/probe_report.md"""
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import stock_3d  # noqa: E402
from pipeline import stock_providers as lib  # noqa: E402
from pipeline import stock_web as web  # noqa: E402

OUT = ROOT / 'output'


def reachable(url):
    if Path(url).is_file():
        return True
    try:
        with requests.get(url, headers=lib.UA, stream=True, timeout=30) as r:
            return r.status_code == 200
    except Exception:  # noqa
        return False


def main():
    OUT.mkdir(exist_ok=True)
    lines = ['# Source check', '', '## API libraries', '']
    queries = {'meme': 'laugh', 'sfx': 'boom', 'music': 'calm', 'art': 'horse', 'space': 'moon'}
    seen = set()
    for kind, items in lib.LIBS.items():
        if kind == 'music':  # background music is switched off
            continue
        for fn, key in items:
            if fn in seen:
                continue
            seen.add(fn)
            if key and not lib.env(key):
                lines.append('- no key: %s (%s)' % (fn.__name__, key))
                continue
            try:
                found = list(fn(queries.get(kind, 'tiger')))[:3]
                ok = bool(found) and reachable(found[0]['url'])
                lines.append('- %s: %s (%d results)' % ('OK' if ok else 'FAIL', fn.__name__, len(found)))
            except Exception as e:  # noqa
                lines.append('- FAIL: %s: %s' % (fn.__name__, lib.redact(e)))
    lines += ['', '## Download-page sites', '']
    for name, (kind, _, _) in web.SITES.items():
        started = time.time()
        before = len(web.WARNINGS)
        found = web.search(name, {'audio': 'explosion', 'meme': 'laugh'}.get(kind, 'ocean'))
        ok = bool(found) and reachable(found[0]['url'])
        hosts = sorted({urlparse(c['url']).netloc or 'downloaded' for c in found})
        lines.append('- %s: %s [%s] %d results %s in %.0f s. %s' % (
            'OK' if ok else 'FAIL', name, kind, len(found), ','.join(hosts), time.time() - started,
            ' | '.join(web.WARNINGS[before:])[:220]))
        print(lines[-1], flush=True)
    lines += ['', '## 3D', '']
    try:
        found = stock_3d.search('chair')
        stock_3d.render(found[0], OUT / 'model.mov', seconds=1)
        lines.append('- OK: 3D render from %s (%d results)' % (found[0]['provider'], len(found)))
    except Exception as e:  # noqa
        lines.append('- FAIL: 3D: ' + lib.redact(e))
    web.close()
    (OUT / 'probe_report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
