"""Debug recorder of the code reels (code reels workflow only). With DEBUG_DIR set it keeps every model request: the full
input, the full reply and thinking, HTTP status, errors, timing, which models were benched, and whether the pipeline
accepted the reply or why not; a flag on empty or cut-off replies; plus a timed copy of the log. The workflow uploads the folder as code-reel-debug-* (a
zip). API keys are removed from everything written. A fault in here never stops a reel.

  python pipeline/code_reel_debug.py DIR [package folder]     writes DIR/SUMMARY.md
"""
import atexit
import base64
import hashlib
import json
import os
import re
import shutil
import sys
import threading
import time

import requests

DIR = os.environ.get('DEBUG_DIR', '')
LOCK = threading.RLock()
LOCAL = threading.local()
RECORDS = []      # every request of this run
PROMPTS = {}      # prompt -> name of the step that sent it
REPLIES = {}      # reply text -> records that got it
STATE = {'ag': None, 'on': False, 'warned': False}
LIMIT = 600000    # most characters kept of one reply or thinking
KEY_SHAPES = re.compile(r'(?<![A-Za-z])(nvapi-|gsk_|sk-|ghp_|github_pat_)[A-Za-z0-9_\-]{12,}')


def safe(fn):
    """A fault of the recorder is reported once and otherwise ignored."""
    def go(*args, **kw):
        try:
            return fn(*args, **kw)
        except Exception as ex:  # noqa
            if not STATE['warned']:
                STATE['warned'] = True
                sys.__stderr__.write('[debug] recorder fault: %s\n' % str(ex)[:200])
    return go


def clean(text):
    text = str(text)
    for name, value in list(os.environ.items()):
        if len(value) >= 8 and re.search(r'KEY|TOKEN|SECRET|PASSWORD', name):
            text = text.replace(value, '[secret removed]')
    return KEY_SHAPES.sub('[secret removed]', text)


def put(name, text, mode='w'):
    with LOCK, open(os.path.join(DIR, name), mode, encoding='utf-8', errors='replace') as fh:
        fh.write(clean(text))


@safe
def event(line):
    put('console.log', '%s %s\n' % (time.strftime('%H:%M:%S'), line), 'a')


class Tee:
    """Passes output on unchanged and copies each line, with the time, into console.log."""

    def __init__(self, real):
        self.real, self.part = real, ''

    def write(self, text):
        n = self.real.write(text)
        with LOCK:
            *lines, self.part = (self.part + text).split('\n')
            for line in lines:
                event(line)
        return n

    def flush(self):
        self.real.flush()

    def __getattr__(self, name):
        return getattr(self.real, name)


def key_name(key):
    for name, label in (('NVIDIA_API_KEY', 'key 1'), ('NVIDIA_API_KEY_2', 'key 2'), ('NVIDIA_API_KEY_3', 'key 3'),
                        ('GROQ_API_KEY', 'groq key'), ('OPENROUTER_API_KEY', 'openrouter key')):
        if key and os.environ.get(name) == key:
            return label
    return 'other key' if key else 'no key'


def benched():
    ag, now = STATE['ag'], time.time()
    if not ag:
        return []
    out = ['%s | %s | off for the run' % (key_name(k), m) for k, m in list(ag.DEAD)]
    out += ['%s | %s | resting %d s' % (key_name(k), m, t - now) for (k, m), t in list(ag.COOL.items()) if t > now]
    return sorted(out)


def picture(url):
    found = re.match(r'data:image/(\w+);base64,(.*)', url, re.S)
    if not found:
        return url[:300]
    raw = base64.b64decode(found.group(2))
    name = 'images/%s.%s' % (hashlib.sha1(raw).hexdigest()[:12], found.group(1).replace('jpeg', 'jpg'))
    with open(os.path.join(DIR, name), 'wb') as fh:
        fh.write(raw)
    return '[picture saved: %s]' % name


def read_input(messages):
    """(all messages as text, text of the last one). Pictures are saved as files."""
    out, last = [], ''
    for m in messages:
        content = m.get('content')
        if isinstance(content, list):
            bits = []
            for part in content:
                if part.get('type') == 'text':
                    last = part['text']
                    bits.append(last)
                else:
                    bits.append(picture(part['image_url']['url']))
            content = '\n'.join(bits)
        else:
            last = str(content)
        out.append('[%s]\n%s' % (m.get('role'), content))
    return '\n\n'.join(out), last


def step_of(text):
    with LOCK:
        found = [(len(p), name) for p, name in PROMPTS.items() if text.startswith(p)]
    if found:
        return max(found)[1]
    if text.startswith(('Say ready', 'What colour is this picture')):
        return 'start check'
    return 'other'


def short(text):
    return re.sub(r'[^A-Za-z0-9.]+', '-', str(text).split('/')[-1])[:40].strip('-') or 'x'


class Record:
    def __init__(self, method, url, key, body):
        body = body or {}
        self.start = time.time()
        self.url, self.key = url, key_name(key)
        host = url.split('/')[2] if '//' in url else url
        self.host = next((n for n in ('nvidia', 'groq', 'openrouter') if n in host), host)
        self.model = body.get('model') or '%s %s' % (method, url.split('/')[-1])
        self.settings = {k: v for k, v in body.items() if k not in ('messages', 'model')}
        self.input, last = read_input(body.get('messages') or [])
        self.step = step_of(last) if body else 'model list'
        self.benched = benched()
        self.status, self.finish, self.usage, self.first, self.seconds = None, None, None, None, None
        self.content, self.thinking, self.errors, self.verdicts, self.headers = [], [], [], [], {}
        self.body, self.streamed = '', False
        with LOCK:
            RECORDS.append(self)
            self.n = len(RECORDS)
        self.file = 'requests/%04d-%s-%s.txt' % (self.n, short(self.model), short(self.step))
        event('#%d sent | %s | %s | %s | %s' % (self.n, self.step, self.host, self.key, self.model))
        self.save()

    def reply(self):
        return ''.join(self.content).split('</think>')[-1]

    def flag(self):
        """A reply that came with no error but is empty or incomplete, else ''."""
        if not self.streamed or self.errors or self.seconds is None or self.step == 'start check':
            return ''
        notes = []
        if not self.reply().strip():
            thought = self.thinking or '</think>' in ''.join(self.content)
            notes.append('EMPTY reply' + (', only thinking came' if thought else ''))
        if self.finish == 'length':
            notes.append('CUT OFF at the size limit')
        elif not self.finish and not notes:
            notes.append('INCOMPLETE, no finish mark')
        return '; '.join(notes)

    def feed(self, line):
        if not line.startswith(b'data:') or line[5:].strip() == b'[DONE]':
            return
        try:
            data = json.loads(line[5:].strip())
        except ValueError:
            self.errors.append('unreadable piece: %r' % line[:500])
            return
        if data.get('error'):
            self.errors.append('provider error inside the reply: %s' % str(data['error'])[:2000])
        self.usage = data.get('usage') or self.usage
        for c in data.get('choices') or []:
            delta = c.get('delta') or {}
            text, thought = delta.get('content'), delta.get('reasoning_content') or delta.get('reasoning')
            if text:
                self.content.append(text)
            if thought:
                self.thinking.append(str(thought))
            if (text or thought) and self.first is None:
                self.first = round(time.time() - self.start, 1)
            self.finish = c.get('finish_reason') or self.finish

    def fail(self, ex):
        note = '%s: %s' % (type(ex).__name__, str(ex)[:2000])
        if note not in self.errors:
            self.errors.append(note)
            event('#%d error | %s' % (self.n, note[:300]))
        if self.seconds is None:
            self.close()
        else:
            self.save()

    def close(self):
        if self.seconds is not None:
            return
        self.seconds = round(time.time() - self.start, 1)
        with LOCK:
            REPLIES.setdefault(self.reply(), []).append(self)
        flag = self.flag()
        event('#%d ended | HTTP %s | %s s | %d reply characters | finish: %s%s'
              % (self.n, self.status, self.seconds, len(''.join(self.content)), self.finish,
                 ' | FLAG: ' + flag if flag else ''))
        self.save()

    def outcome(self):
        if self.verdicts:
            return 'accepted' if self.verdicts[-1][0] else 'rejected'
        if self.status and self.status >= 400:
            return 'HTTP %s' % self.status
        if self.errors:
            return 'failed'
        return 'no reply yet' if self.seconds is None else 'replied'

    def why(self):
        if self.verdicts and not self.verdicts[-1][0]:
            return self.verdicts[-1][1]
        if self.errors:
            return self.errors[-1]
        return self.body if self.status and self.status >= 400 else ''

    @safe
    def save(self):
        content, thinking = ''.join(self.content), ''.join(self.thinking)
        head = [('request', '#%d' % self.n), ('step', self.step), ('provider', self.host), ('key', self.key),
                ('model', self.model), ('address', self.url),
                ('sent at', time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(self.start))),
                ('settings', json.dumps(self.settings, ensure_ascii=False)), ('HTTP status', self.status),
                ('outcome', self.outcome()), ('flag', self.flag()), ('seconds', self.seconds), ('first output after (s)', self.first),
                ('finish reason', self.finish), ('usage', self.usage), ('reply headers', self.headers or '')]
        parts = ['\n'.join('%s: %s' % row for row in head),
                 '=== CHECKS BY THE PIPELINE ===\n' + '\n'.join(
                     '%s | %s' % ('accepted' if ok else 'REJECTED', why) for ok, why in self.verdicts),
                 '=== ERRORS ===\n' + '\n'.join(self.errors),
                 '=== MODELS BENCHED WHEN THIS WAS SENT ===\n' + '\n'.join(self.benched),
                 '=== INPUT SENT ===\n' + self.input,
                 '=== REPLY ===\n' + (content or self.body)[:LIMIT],
                 '=== THINKING ===\n' + thinking[:LIMIT]]
        put(self.file, '\n\n'.join(parts) + '\n')
        row = {'n': self.n, 'file': self.file, 'step': self.step, 'provider': self.host, 'key': self.key,
               'model': self.model, 'outcome': self.outcome(), 'flag': self.flag(), 'status': self.status, 'seconds': self.seconds,
               'first': self.first, 'sent_chars': len(self.input), 'reply_chars': len(content),
               'thinking_chars': len(thinking), 'finish': self.finish, 'why': self.why()[:600]}
        put('index.jsonl', json.dumps(row, ensure_ascii=False) + '\n', 'a')


@safe
def judged(args, ok, why, step=None):
    """Notes on the request that produced a reply whether the pipeline accepted it."""
    last = getattr(LOCAL, 'last', None)
    record = last
    if args and isinstance(args[0], str):
        with LOCK:
            found = list(REPLIES.get(args[0].split('</think>')[-1], []))
        if found:   # equal replies: the same step first, then one not yet judged, then this thread's own
            record = max(found, key=lambda r: (r.step == step, not r.verdicts, r is last, r.n))
    if record and (ok, why) not in record.verdicts:
        record.verdicts.append((ok, why))
        event('#%d %s | %s' % (record.n, 'accepted' if ok else 'REJECTED', why[:300]))
        record.save()


def watch(step, parse):
    """parse() unchanged, with its result noted."""
    def go(*args, **kw):
        try:
            result = parse(*args, **kw)
        except BaseException as ex:
            judged(args, False, '%s: %s' % (step, str(ex)[:2000]), str(step))
            raise
        judged(args, True, str(step), str(step))
        return result
    return go


@safe
def attach(record, r, streaming):
    record.status = r.status_code
    record.headers = {k: v for k, v in r.headers.items() if re.search(r'retry|limit|request-id', k, re.I)}
    if r.status_code >= 400 or not streaming:
        record.body = r.text[:LIMIT]
        record.close()
        return
    record.streamed = True
    lines, shut = r.iter_lines, r.close

    def iter_lines(*args, **kw):
        try:
            for line in lines(*args, **kw):
                safe(record.feed)(line)
                yield line
        except GeneratorExit:
            raise
        except BaseException as ex:
            safe(record.fail)(ex)
            raise
        finally:
            safe(record.close)()

    def close():
        safe(record.close)()
        shut()

    r.iter_lines, r.close = iter_lines, close


def wrap_http(method, send):
    def go(url, *args, **kw):
        key = str((kw.get('headers') or {}).get('Authorization', '')).replace('Bearer ', '')
        record = safe(Record)(method, url, key, kw.get('json'))
        LOCAL.last = record
        try:
            r = send(url, *args, **kw)
        except BaseException as ex:
            if record:
                safe(record.fail)(ex)
            raise
        if record:
            attach(record, r, kw.get('stream'))
        return r
    return go


def wrap_stream(send):
    """Errors raised while a reply is being read (silence, out of time) belong to the request too."""
    def go(url, key, body):
        before = getattr(LOCAL, 'last', None)
        try:
            return send(url, key, body)
        except BaseException as ex:
            record = getattr(LOCAL, 'last', None)
            if record and record is not before:
                safe(record.fail)(ex)
            else:
                event('not sent | %s | %s | %s' % (body.get('model'), key_name(key), str(ex)[:200]))
            raise
    return go


@safe
def start():
    """Call before the first model request."""
    if not DIR or STATE['on']:
        return
    for name in ('requests', 'images'):
        os.makedirs(os.path.join(DIR, name), exist_ok=True)
    STATE['on'] = True
    sys.stdout, sys.stderr = Tee(sys.stdout), Tee(sys.stderr)
    requests.post = wrap_http('POST', requests.post)
    requests.get = wrap_http('GET', requests.get)
    atexit.register(finish)


@safe
def finish():
    for record in list(RECORDS):
        if record.seconds is None:
            record.errors.append('the run ended before this reply finished')
            record.close()
    summarise(DIR)


def named(prompt, step):
    with LOCK:
        PROMPTS[prompt] = str(step)


@safe
def hook(base, ag):
    """Call after every install of code_reel_probe.py, just before base.main()."""
    if not STATE['on']:
        return
    STATE['ag'] = ag
    studio, orm = sys.modules.get('__main__'), sys.modules.get('code_reel_openrouter')
    par, review = sys.modules.get('code_reel_parallel'), sys.modules.get('code_reel_review')

    def wrap_ask(ask):
        def go(what, prompt, parse, *args, **kw):
            named(prompt, what)
            return ask(what, prompt, watch(what, parse), *args, **kw)
        return go

    if hasattr(studio, 'with_backup'):
        studio.ask = wrap_ask(studio.ask)
    if orm:
        orm.ask_or = wrap_ask(orm.ask_or)

    if par:
        run = par.Writers.run

        def writers_run(self, tasks, after=None):
            watched = {}
            for name, (prompt, parse, size) in tasks.items():
                step = 'scene %d' % (name + 1) if isinstance(name, int) else str(name)
                if 'A director saw' in prompt:
                    step += ' rewrite'
                named(prompt, step)
                watched[name] = (prompt, watch(step, parse), size)
            return run(self, watched, after)

        par.Writers.run = writers_run

    if review:
        see = review.see

        def seeing(base_, ag_, prompt, image, deadline):
            named(prompt, 'picture review')
            answer = see(base_, ag_, prompt, image, deadline)
            if answer is None:
                event('picture review: no reviewer gave an answer')
            else:
                judged((), True, 'picture review: %s' % json.dumps(answer, ensure_ascii=False)[:1500])
            return answer

        review.see = seeing

    ask = ag.ask

    def ag_ask(prompt, check, size, avoid=None):
        step = 'writer: ' + ' '.join(prompt.split())[:40]
        named(prompt, step)
        return ask(prompt, watch(step, check), size, avoid)

    ag.ask = ag_ask
    tidy = base.tidy

    def checked_tidy(text):
        try:
            return tidy(text)
        except ValueError as ex:
            judged((text,), False, 'not readable JSON: %s' % str(ex)[:500])
            raise

    base.tidy = checked_tidy
    base.stream = wrap_stream(base.stream)
    if hasattr(base, 'raw_stream'):
        base.raw_stream = wrap_stream(base.raw_stream)


def read_lines(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as fh:
            return fh.read().splitlines()
    except OSError:
        return []


def said(row):
    return row['outcome'] + (' [%s]' % row['flag'] if row.get('flag') else '')


def reason(row):
    """What was wrong, without the step's name, so that equal failures can be counted."""
    why = ' '.join(row['why'].split())
    if why.startswith(row['step'] + ': '):
        why = why[len(row['step']) + 2:]
    if row['outcome'] in ('accepted', 'replied'):
        return row.get('flag') or ''
    head = row['outcome'] + (' [%s]' % row['flag'] if row.get('flag') else '')
    return head + (': ' + why if why else '')


def top_reasons(bad):
    """The five most common failure reasons of each model, with example request numbers."""
    models = {}
    for r in bad:
        text = reason(r)
        key = re.sub(r'[0-9a-f]{8,}|\d+', 'N', text)[:120]
        found = models.setdefault('%s %s' % (r['provider'], r['model']), {}).setdefault(key, [text, []])
        found[1].append(r['n'])
    out = []
    for name, found in sorted(models.items()):
        out.append('- %s' % name)
        out += ['  - %d× %s (%s)' % (len(numbers), text[:220], ', '.join('#%d' % n for n in numbers[:5]))
                for text, numbers in sorted(found.values(), key=lambda v: -len(v[1]))[:5]]
    return out or ['None.']


def summarise(folder, package=None):
    """SUMMARY.md from what is on disk, so it also works after a killed run. Returns the short part."""
    rows = {}
    for line in read_lines(os.path.join(folder, 'index.jsonl')):
        try:
            row = json.loads(line)
            rows[row['n']] = row
        except (ValueError, KeyError):
            pass
    log = read_lines(os.path.join(folder, 'console.log'))
    if not rows and not log:
        return ''
    if package and os.path.isdir(package):
        shutil.copytree(package, os.path.join(folder, 'package'), dirs_exist_ok=True)
    rows = [rows[n] for n in sorted(rows)]
    bad = [r for r in rows if r['outcome'] not in ('accepted', 'replied') or r.get('flag')]

    models, steps = {}, {}
    for r in rows:
        models.setdefault('%s %s' % (r['provider'], r['model']), []).append(r)
        steps.setdefault(r['step'], []).append(r)

    def counts(group):
        found = {}
        for r in group:
            found[r['outcome']] = found.get(r['outcome'], 0) + 1
        times = [r['seconds'] for r in group if r['seconds'] is not None]
        flagged = sum(1 for r in group if r.get('flag'))
        return '%d requests (%s), %d empty or cut off, average %.0f s' % (len(group), ', '.join(
            '%d %s' % (v, k) for k, v in sorted(found.items())), flagged, sum(times) / max(1, len(times)))

    env = os.environ.get
    top = ['# Code reel debug', 'Run %s, attempt %s, commit %s' % (env('GITHUB_RUN_NUMBER', '-'),
           env('GITHUB_RUN_ATTEMPT', '-'), env('GITHUB_SHA', '-')[:8]),
           '%d requests, %d with a problem' % (len(rows), len(bad)), '', '## By model']
    top += ['- %s: %s' % (name, counts(group)) for name, group in sorted(models.items())]
    out = top + ['', '## Top failure reasons by model'] + top_reasons(bad)
    out += ['', '## By step, in order of the requests']
    out += ['- **%s**: %s' % (name, ' → '.join('#%d %s %s: %s' % (r['n'], r['model'].split('/')[-1], r['key'],
            said(r)) for r in group)) for name, group in steps.items()]
    out += ['', '## Every problem']
    out += ['- #%d %s | %s %s | %s | %s | `%s`' % (r['n'], r['step'], r['model'], r['key'], said(r),
            ' '.join(r['why'].split())[:300], r['file']) for r in bad] or ['None.']
    warnings = [v for v in log if '::warning::' in v or 'Traceback' in v]
    out += ['', '## Warnings', '```'] + (warnings or ['none']) + ['```']
    out += ['', '## End of the log', '```'] + log[-40:] + ['```', '']
    with open(os.path.join(folder, 'SUMMARY.md'), 'w', encoding='utf-8') as fh:
        fh.write(clean('\n'.join(out)))
    return clean('\n'.join(top))


if __name__ == '__main__':
    brief = summarise(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    if brief and os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as fh:
            fh.write(brief.replace('# Code reel debug', '### Debug') + '\n')
