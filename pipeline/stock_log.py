"""Timed run log on top of stock_dress.py. Every step is written to output/run_log.txt as it happens (so a crash still
leaves it), and the report gets a table of where the time went. Every line also shows how far the run is.
Nothing about the video changes. API keys are removed.
Run: python pipeline/stock_log.py jobs/stock.json"""
import datetime
import os
import re
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import stock_dress  # noqa: E402,F401  (installs the earlier layers)

sync = stock_dress.sync
snd, sv, fx = sync.snd, sync.sv, sync.fx
lib, web = sv.lib, sv.web

START = time.time()
LOCK = threading.Lock()
TOTALS, SLOWEST, SCENES, MARK = {}, [], [], [START]
SLOTS, SEARCHED, DONE = {}, {}, set()  # per scene number: footage to search, footage searched; scenes finished
sv.OUT.mkdir(parents=True, exist_ok=True)
LOG = sv.OUT / 'run_log.txt'
LOG.write_text('Stock Video run log, started %s UTC. Times are minutes:seconds since the start.\n'
               % datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S'), encoding='utf-8')


def clean(text):
    text = str(text)
    for name, value in os.environ.items():
        if re.search('KEY|TOKEN|SECRET|CLIENT_ID', name) and len(value.strip()) >= 8:
            text = text.replace(value.strip(), '***')
    return re.sub(r'(?i)((?:api[-_]?key|key|token|signature|sig)=)[^&\s\'"]+', r'\1***', text)


def stamp():
    m, s = divmod(time.time() - START, 60)
    return '[%3d:%04.1f]' % (m, s)


def count_footage(pkg):
    """Footage each scene has to search: its own visual or one per cut, plus its picture layers."""
    SLOTS.clear()
    SEARCHED.clear()
    DONE.clear()
    drawn = ('text', 'arrow', 'circle', 'title', 'stamp')
    for n, s in enumerate(sync.narrated(pkg)):
        visuals = [c for c in s.get('cuts') or [s] if str(c.get('type') or 'auto').lower() not in ('words', 'color')]
        SLOTS[n] = len(visuals) + len([l for l in s.get('layers') or [] if l.get('kind') not in drawn])


def searched(n, k):
    if n in SLOTS:
        SEARCHED[n] = min(SLOTS[n], SEARCHED.get(n, 0) + k)


def progress():
    if not SLOTS:
        return ''
    left = len(SLOTS) - len(DONE)
    text = ' [scenes %d/%d done, %d left | footage %d/%d searched' % (
        len(DONE), len(SLOTS), left, sum(SEARCHED.values()), sum(SLOTS.values()))
    if SCENES and left:
        text += ' | about %.0f min of scenes left' % (sum(s for _, s in SCENES) / len(SCENES) * left / 60)
    return text + ']'


def log(*a):
    line = clean(' '.join(str(x) for x in a))
    if len(a) == 3 and a[0] == 'scene':
        SCENES.append((a[1], time.time() - MARK[0]))
        MARK[0] = time.time()
        DONE.add(a[1] - 1)
        searched(a[1] - 1, SLOTS.get(a[1] - 1, 0))
    with LOCK:
        when = stamp() + progress()
        print('[stock]', when, line, flush=True)
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(when + ' ' + line + '\n')


def count(step, seconds, failed, what):
    with LOCK:
        row = TOTALS.setdefault(step, [0, 0, 0.0, 0.0])
        row[0] += 1
        row[1] += int(failed)
        row[2] += seconds
        row[3] = max(row[3], seconds)
        SLOWEST.append((seconds, step, what))
        SLOWEST.sort(key=lambda r: -r[0])
        del SLOWEST[12:]


def timed(step, fn, describe, result=None, announce=False, quiet_under=0.0):
    """Wrap fn: time it, count it, and log what happened (errors included, then raised as before)."""
    def run(*args, **kw):
        try:
            what = clean(describe(*args, **kw))[:90]
        except Exception:  # noqa
            what = ''
        if announce:
            log('start', step, what)
        begin = time.time()
        try:
            out = fn(*args, **kw)
        except BaseException as e:
            seconds = time.time() - begin
            count(step, seconds, True, what)
            log('FAIL', step, '%.1f s' % seconds, what, '->', clean(e)[:400])
            raise
        seconds = time.time() - begin
        count(step, seconds, False, what)
        if seconds >= quiet_under:
            extra = ''
            try:
                extra = result(out) if result else ''
            except Exception:  # noqa
                pass
            log('done', step, '%.1f s' % seconds, what, extra)
        return out
    return run


# ------------------------------------------------------------------ library searches (they run side by side)
_run_lib = sv.run_lib


def run_lib(item, q):
    name = item[0].__name__
    before = len(sv.ERRORS)
    begin = time.time()
    found = _run_lib(item, q)
    seconds = time.time() - begin
    errors = [e for e in sv.ERRORS[before:] if e.startswith(name + ':')]
    if seconds >= 0.05 or found:  # a library already dropped for this run answers at once
        count('library ' + name, seconds, bool(errors), q[:60])
        log('library', name, '%.1f s' % seconds, '"%s"' % q[:60], 'failed' if errors else '%d results' % len(found))
    return found


# ------------------------------------------------------------------ report
def summary():
    rows = ['', 'Where the time went (library searches run side by side, and a website search includes its page loads):',
            '', '| step | calls | failed | total s | longest s |', '|---|---|---|---|---|']
    for name, (n, bad, total, longest) in sorted(TOTALS.items(), key=lambda t: -t[1][2]):
        rows.append('| %s | %d | %d | %.0f | %.1f |' % (name, n, bad, total, longest))
    rows += ['', 'Slowest single steps:']
    rows += ['- %.1f s, %s %s' % (s, step, what.replace('|', ' ')) for s, step, what in SLOWEST]
    if SCENES:
        rows += ['', 'Seconds per scene: ' + ', '.join('%s: %.0f' % s for s in SCENES)]
    rows += ['', 'Whole run so far: %.1f min. Every step and every warning: run_log.txt.' % ((time.time() - START) / 60)]
    return rows


_make = sv.make


def make(pkg, report):
    log('package', pkg.get('title'), '-', len(pkg.get('scenes') or []), 'scenes')
    try:
        count_footage(pkg)
    except Exception as e:  # noqa
        sv.note('progress count', e)
    try:
        _make(pkg, report)
    except BaseException as e:
        import traceback
        log('RUN FAILED', clean(''.join(traceback.format_exception(type(e), e, e.__traceback__)))[-3000:])
        raise
    finally:
        for w in web.WARNINGS:
            log('website warning', w)
        report += summary()
        log('finished, warnings in total:', len(set(sv.ERRORS + web.WARNINGS)))


def gemini_task(models, body):
    return body['contents'][0]['parts'][0]['text'].replace('\n', ' ')[:60]


_tts = sv.tts


def tts(text, style, out):
    _tts(text, style, out)
    MARK[0] = time.time()  # scene times start after the voice


download = timed('download', sync.download, lambda c, *a: c['provider'] + ' ' + c['url'].split('?')[0][-60:],
                 lambda p: '' if p else 'NOTHING SAVED')
download.n = sync.download.n  # the file counter lives on whatever is called sv.download
sync.download = sv.download = download

sv.log = log
sv.run_lib = run_lib
sv.gemini_call = timed('Gemini', sv.gemini_call, gemini_task, announce=True)
web.visit = timed('website page', web.visit, lambda url, ext: url, lambda r: '%d files' % len(r[0]), announce=True)
web.several = timed('website search', web.several, lambda kind, q, *a, **k: '%s "%s"' % (kind, q),
                    lambda r: '%d results' % sum(len(x) for x in r), announce=True)
snd._tts = timed('voice', snd._tts, lambda text, *a: '%d words' % len(text.split()), announce=True)
snd._word_times = timed('word timing', snd._word_times, lambda words, *a: '%d words' % len(words), announce=True)
fx.ff = timed('ffmpeg', fx.ff, lambda *a: Path(str(a[-1])).name, quiet_under=10)
sv.tts, sv.make = tts, make

if __name__ == '__main__':
    sv.main()
