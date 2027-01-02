"""On top of stock_repair.py:
- Frames and overlays appear only when the package asks ("frame" on a scene or cut, or "auto_frames": true).
- When no option passes the bar, the best scored one from the line's own searches is used, or an unjudged one if Gemini
  could not score. A stand-in meme, 3D object or words on screen come only when those searches gave nothing usable.
- Footage used this way is not padded with unrelated stand-ins."""
from pipeline import stock_repair

search, sync, sv = stock_repair.search, stock_repair.sync, stock_repair.sv
BEST = {}  # (line, wanted) -> {url: ((tier, score), candidate)}
KEPT = set()  # lines filled with a weak option

_ask, _judge = search.ask, search.judge


def ask(chunk, audience):
    """As before, but every score is remembered, also the ones below the bar."""
    rows, real = [], sv.gemini.extract_json

    def read(text):
        j = real(text)
        rows.extend(j.get('scores') or [])
        return j

    sv.gemini.extract_json = read
    try:
        _ask(chunk, audience)
    finally:
        sv.gemini.extract_json = real
    for row in rows:
        try:
            label = str(row['id']).strip().rstrip(':').upper()
            g = chunk[ord(label[0]) - ord('A')]
            c = g['shown'][int(label[1:])][0]
            rank = (0 if row.get('watermark') else 3, float(row['score']))
            BEST.setdefault((g['line'], g['wanted']), {})[c['url']] = (rank, c)
        except Exception:  # noqa  an unknown id or a broken row
            continue


def judge(groups, audience):
    _judge(groups, audience)
    for g in groups:  # what could not be scored ranks below scored ones, above watermarked ones
        found = BEST.setdefault((g['line'], g['wanted']), {})
        for c in g['cands']:
            found.setdefault(c['url'], ((1 if c['provider'] in sv.web.SITES else 2, 0.0), c))


def key(cfg, line):
    return line, str(cfg.get('visual') or cfg.get('search'))


_literal = sync._find


def literal(scene, genre, audience, skip, want):
    s = search.spec({k: v for k, v in scene.items() if k != 'url'}, genre)
    before, draft = len(sv.ERRORS), dict(scene)
    picks = _literal(draft, genre, audience, skip, want)
    if not picks and s and not scene.get('fallback'):
        found = BEST.get((scene['narration'], s['wanted']), {})
        for (tier, score), c in sorted(found.values(), key=lambda x: x[0], reverse=True):
            if c['url'] in skip or not sync.download(c):
                continue
            sv.ERRORS[before:] = [x for x in sv.ERRORS[before:] if not x.startswith('scene: nothing relevant')]
            how = 'scored %.0f/10' % score if tier in (0, 3) else 'not judged'
            sv.note('weak footage used', '%s (%s)' % (s['wanted'][:60], how))
            KEPT.add(key(scene, scene['narration']))
            return [dict(c, focus=c.get('focus') or [0.5, 0.5])]
    scene.clear()
    scene.update(draft)
    return picks


_stand_in = sync.stand_in


def stand_in(cfg, line, *args):
    return {} if key(cfg, line) in KEPT else _stand_in(cfg, line, *args)


_make = sv.make


def make(pkg, report):
    if pkg.get('auto_frames') is None and 'auto_frames' not in (pkg.get('preset') or {}):
        pkg['auto_frames'] = False
    _make(pkg, report)


sync._find, sync.stand_in, search.ask, search.judge, sv.make = literal, stand_in, ask, judge, make
