#!/usr/bin/env python3
"""Debug recorder of the auto reels. With DEBUG_DIR set, every Python process of the job records its model calls
(text, voice, pictures) and its log in that folder:
  TIMELINE.txt  everything in the order it happened: log lines, each request with its full input, each reply or error
  requests/     the same, one file per request
  files/        pictures and sound that were sent or received
  SUMMARY.md    by provider and model, and every failed or rejected request:  python auto_reels_debug.py DIR
Keys and tokens are removed. A fault in here never stops a reel.
"""
import atexit
import base64
import fcntl
import hashlib
import importlib.abc
import importlib.util
import io
import json
import os
import re
import sys
import threading
import time
from urllib.parse import urlsplit

DIR = os.environ.get('DEBUG_DIR', '')
# downloads of tools and model weights, not model calls
SKIP = re.compile(r'(^|\.)(huggingface\.co|hf\.co|pytorch\.org|github\.com|githubusercontent\.com|pypi\.org)$')
SHAPES = re.compile(r'(?<![A-Za-z])(nvapi-|gsk_|sk-|hf_|ghp_|github_pat_|AIza)[A-Za-z0-9_\-]{12,}')
IN_URL = re.compile(r'([?&](?:key|token|api_key|apikey|sig|signature|x-amz-[a-z-]+)=)[^&\s"]+', re.I)
BIG = 6 * 1024 * 1024   # larger files are only counted
LOCK = threading.RLock()
LOCAL = threading.local()
OPEN = []   # calls of this process
STATE = {'on': False, 'warned': False}


def safe(fn):
    def go(*args, **kw):
        try:
            return fn(*args, **kw)
        except Exception as ex:  # noqa
            if not STATE['warned']:
                STATE['warned'] = True
                sys.__stderr__.write('[debug] recorder fault: %s\n' % str(ex)[:200])
    return go


def clean(text):
    for name, value in list(os.environ.items()):
        if len(value) >= 8 and re.search(r'KEY|TOKEN|SECRET|PASSWORD|CONF$|ACCOUNT_ID', name):
            text = text.replace(value, '[%s removed]' % name)
    return IN_URL.sub(r'\1[removed]', SHAPES.sub('[secret removed]', text))


@safe
def add(name, text):
    with LOCK, open(os.path.join(DIR, name), 'a', encoding='utf-8', errors='replace') as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.write(clean(text))


def log(text):
    add('TIMELINE.txt', '%s %s\n' % (time.strftime('%H:%M:%S'), text))


def index(n, **row):
    add('index.jsonl', json.dumps(dict(row, n=n), ensure_ascii=False) + '\n')


def number():
    """The next request number, shared by all processes of the job."""
    with LOCK, open(os.path.join(DIR, '.counter'), 'a+') as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.seek(0)
        n = int(fh.read() or 0) + 1
        fh.truncate(0)
        fh.write(str(n))
    return n


def save_file(raw, mime):
    if len(raw) > BIG:
        return '[%d bytes, too large to keep]' % len(raw)
    ext = re.sub(r'[^a-z0-9]', '', str(mime).split(';')[0].split('/')[-1].lower())[:5] or 'bin'
    name = 'files/%s.%s' % (hashlib.sha1(raw).hexdigest()[:12], ext)
    with open(os.path.join(DIR, name), 'wb') as fh:
        fh.write(raw)
    return '[%d bytes: %s]' % (len(raw), name)


def unpack(value, mime=''):
    """The same data, with long base64 parts saved as files."""
    if isinstance(value, dict):
        mime = value.get('mimeType') or value.get('mime_type') or mime
        return {k: unpack(v, mime) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [unpack(v, mime) for v in value]
    if isinstance(value, str) and len(value) > 500:
        found = re.match(r'data:([\w./+-]+);base64,', value)
        data = value[found.end():] if found else value
        if found or (len(value) > 2000 and re.fullmatch(r'[A-Za-z0-9+/\r\n]+={0,2}', data)):
            try:
                return save_file(base64.b64decode(data), found.group(1) if found else mime)
            except ValueError:
                pass
    return value


def show(value, pad=''):
    """Data as indented text in which long, multi-line prompts stay readable."""
    def nested(v):
        if (isinstance(v, (dict, list)) and v) or (isinstance(v, str) and '\n' in v):
            return '\n' + show(v, pad + '  ')
        return ' ' + (v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, default=str))

    if isinstance(value, dict) and value:
        return '\n'.join('%s%s:%s' % (pad, k, nested(v)) for k, v in value.items())
    if isinstance(value, list) and value:
        return '\n'.join('%s-%s' % (pad, nested(v)) for v in value)
    return pad + str(value).replace('\n', '\n' + pad)


def stream_text(text):
    """A streamed reply put together: the answer, the thinking, and whatever else was sent."""
    answer, thought, notes = [], [], []
    for line in text.split('\n'):
        line = line.strip()
        if not line or line == 'data: [DONE]' or line.startswith((':', 'event:')):
            continue
        try:
            data = json.loads(line[5:] if line.startswith('data:') else line)
            for c in data.get('choices') or []:
                delta = c.get('delta') or {}
                answer.append(delta.get('content') or '')
                thought.append(str(delta.get('reasoning_content') or delta.get('reasoning') or ''))
                if c.get('finish_reason'):
                    notes.append('finish reason: %s' % c['finish_reason'])
            for k in ('error', 'usage'):
                if data.get(k):
                    notes.append('%s: %s' % (k, data[k]))
        except (ValueError, AttributeError):
            notes.append(line)
    out = ''.join(answer) or '(no answer text)'
    if ''.join(thought):
        out += '\n--- thinking ---\n' + ''.join(thought)
    return out + ('\n--- also sent ---\n' + '\n'.join(notes) if notes else '')


def describe(raw, ctype):
    if not raw:
        return '(empty)'
    if re.match(r'(image|audio|video)/', ctype) or 'octet-stream' in ctype:
        return save_file(raw, ctype)
    text = raw.decode('utf-8', 'replace')
    if 'event-stream' in ctype or text.startswith('data:'):
        return stream_text(text)
    try:
        return show(unpack(json.loads(text)))
    except ValueError:
        return text


class Call:
    def __init__(self, method, url, auth='', sent='', model=''):
        parts = urlsplit(url)
        found = re.search(r'/models/([^/:]+):|/ai/run/(.+)$', parts.path)
        self.model = model or (found and (found.group(1) or found.group(2))) or parts.path.rstrip('/').split('/')[-1] or '-'
        self.host = parts.hostname or '?'
        key = next((k for k, v in os.environ.items() if len(v) >= 8 and v in auth), 'unknown key' if auth else 'no key')
        self.n, self.start = number(), time.time()
        self.status, self.done, self.verdict, self.ctype, self.note = None, False, '', '', ''
        self.chunks, self.size = [], 0
        short = re.sub(r'[^A-Za-z0-9.]+', '-', self.model.split('/')[-1])[:40].strip('-') or 'x'
        self.file = 'requests/%04d-%s.txt' % (self.n, short)
        text = '%s %s\nkey: %s\n----- #%d INPUT -----\n%s\n' % (method.upper(), url, key, self.n, sent)
        add(self.file, text)
        log('>>> #%d sent | %s | %s\n%s' % (self.n, self.host, self.model, text))
        index(self.n, file=self.file, provider=self.host, model=self.model, outcome='no reply')
        OPEN.append(self)
        LOCAL.last = self

    def take(self, chunk):
        chunk = chunk.encode('utf-8') if isinstance(chunk, str) else chunk
        self.size += len(chunk)
        if self.size <= 5 * BIG:
            self.chunks.append(chunk)

    def finish(self, body=None, error=''):
        if self.done:
            return
        self.done = True
        seconds = round(time.time() - self.start, 1)
        body = b''.join(self.chunks) if body is None else body
        text = 'HTTP %s | %s s%s\n----- #%d REPLY -----\n%s\n' % (self.status or '-', seconds, self.note, self.n,
                                                                  describe(body, self.ctype))
        if error:
            text += '----- #%d ERROR -----\n%s\n' % (self.n, error)
        add(self.file, text)
        log('<<< #%d reply | %s | %s | %s' % (self.n, self.host, self.model, text))
        bad = (self.status or 0) >= 400
        outcome = 'HTTP %s' % self.status if bad else 'failed' if error else 'ok'
        why = error or (body[:600].decode('utf-8', 'replace') if bad else '')
        index(self.n, outcome=outcome, seconds=seconds, why=why[:600])


@safe
def judged(ok, why):
    """Notes whether the pipeline accepted the latest reply of this thread."""
    call = getattr(LOCAL, 'last', None)
    if not STATE['on'] or not call or call.verdict:
        return
    call.verdict = 'accepted' if ok else 'rejected'
    line = '#%d %s | %s' % (call.n, 'accepted' if ok else 'REJECTED', why)
    add(call.file, line + '\n')
    log(line)
    index(call.n, outcome=call.verdict, why='' if ok else why[:600])


@safe
def begin(method, url, headers, body, params=None, files=None):
    if SKIP.search(urlsplit(url).hostname or ''):
        return None
    auth = ' '.join(str(v) for k, v in headers.items() if k.lower() in ('authorization', 'x-goog-api-key', 'x-auth-key'))
    data = body
    if isinstance(data, (bytes, str)):
        try:
            data = json.loads(data)
        except ValueError:
            pass
    if isinstance(data, bytes):
        sent = save_file(data, '')
    elif data is None:
        sent = '(no body)'
    elif hasattr(data, 'read'):
        sent = '[file upload]'
    else:
        sent = show(unpack(data))
    for name, value in (files.items() if hasattr(files, 'items') else files or []):
        content = value[1] if isinstance(value, (tuple, list)) else value
        content = save_file(content, '') if isinstance(content, bytes) else content if isinstance(content, str) else '[file]'
        sent += '\nform field %s: %s' % (name, content)
    if params:
        sent += '\nparams: %s' % (params,)
    return Call(method, url, auth, sent, str(data.get('model') or '') if isinstance(data, dict) else '')


@safe
def attach(call, r, streaming):
    call.status = r.status_code
    call.ctype = r.headers.get('content-type', '').lower()
    limits = {k: v for k, v in r.headers.items() if re.search(r'retry|ratelimit|request-id', k, re.I)}
    call.note = '\nheaders: %s' % limits if limits else ''
    if r.status_code >= 400 or not streaming:
        call.finish(r.content)
        return
    read, shut = r.iter_content, r.close

    def iter_content(*args, **kw):
        chunks = read(*args, **kw)

        def go():
            try:
                for chunk in chunks:
                    safe(call.take)(chunk)
                    yield chunk
            except GeneratorExit:
                raise
            except BaseException as ex:
                safe(call.finish)(None, '%s: %s' % (type(ex).__name__, ex))
                raise
            finally:
                safe(call.finish)()
        return go()

    def close():
        safe(call.finish)()
        shut()

    r.iter_content, r.close = iter_content, close


def patch_requests(requests):
    session = requests.sessions.Session
    plain = session.request

    def request(self, method, url, *args, **kw):
        call = safe(lambda: begin(method, str(url), dict(self.headers, **(kw.get('headers') or {})),
                                  kw.get('json') if kw.get('json') is not None else kw.get('data'),
                                  kw.get('params'), kw.get('files')))()
        try:
            r = plain(self, method, url, *args, **kw)
        except BaseException as ex:
            if call:
                safe(call.finish)(b'', '%s: %s' % (type(ex).__name__, ex))
            raise
        if call:
            attach(call, r, kw.get('stream') or self.stream)
        return r

    session.request = request


def patch_urllib(module):
    """Only the Gemini calls made without requests; other downloads pass untouched."""
    import urllib.error
    import urllib.response
    plain = module.urlopen

    def urlopen(url, data=None, *args, **kw):
        full = str(getattr(url, 'full_url', url))
        if urlsplit(full).hostname != 'generativelanguage.googleapis.com':
            return plain(url, data, *args, **kw)
        headers = dict(url.header_items()) if hasattr(url, 'header_items') else {}
        body = data if data is not None else getattr(url, 'data', None)
        call = begin('POST' if body else 'GET', full, headers, body)
        try:
            r = plain(url, data, *args, **kw)
            raw = r.read()
        except urllib.error.HTTPError as ex:
            raw = ex.read()
            if call:
                call.status = ex.code
                safe(call.finish)(raw)
            raise urllib.error.HTTPError(full, ex.code, ex.msg, ex.hdrs, io.BytesIO(raw)) from None
        except BaseException as ex:
            if call:
                safe(call.finish)(b'', '%s: %s' % (type(ex).__name__, ex))
            raise
        if call:
            call.status, call.ctype = r.status, r.headers.get('content-type', '')
            safe(call.finish)(raw)
        out = urllib.response.addinfourl(io.BytesIO(raw), r.headers, full, r.status)
        out.getheader = r.headers.get
        return out

    module.urlopen = urlopen


def keep_files(value):
    """A model's result, with the files it wrote (pictures, sound) copied into the debug folder."""
    if isinstance(value, dict):
        return {k: keep_files(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [keep_files(v) for v in value]
    if isinstance(value, str) and os.path.isfile(value):
        with open(value, 'rb') as fh:
            return '%s %s' % (value, save_file(fh.read(), os.path.splitext(value)[1].lstrip('.')))
    return value


def watch_job(job, call):
    read = job.result

    def result(*args, **kw):
        try:
            got = read(*args, **kw)
        except BaseException as ex:
            safe(call.finish)(b'', '%s: %s' % (type(ex).__name__, ex))
            raise
        safe(lambda: call.finish(show(keep_files(got)).encode('utf-8')))()
        return got

    job.result = result


def patch_gradio(module):
    """Hugging Face Spaces (picture models). The renderer calls submit(); predict() goes through it too."""
    plain = module.Client.submit

    def submit(self, *args, **kw):
        call = safe(lambda: Call('CALL', str(getattr(self, 'src', 'https://hf.space')),
                                 sent=show(unpack({'arguments': list(args), 'options': kw})),
                                 model=str(getattr(self, 'space_id', '') or '')))()
        try:
            job = plain(self, *args, **kw)
        except BaseException as ex:
            if call:
                safe(call.finish)(b'', '%s: %s' % (type(ex).__name__, ex))
            raise
        if call:
            safe(watch_job)(job, call)
        return job

    module.Client.submit = submit


class Late(importlib.abc.MetaPathFinder):
    """Patches a library when it is imported, so that no process loads it only for the recorder."""

    def __init__(self, hooks):
        self.hooks = hooks

    def find_spec(self, name, path=None, target=None):
        hook = self.hooks.pop(name, None)
        if not hook:
            return None
        spec = importlib.util.find_spec(name)
        if spec and spec.loader:
            run = spec.loader.exec_module

            def exec_module(module):
                run(module)
                safe(hook)(module)

            spec.loader.exec_module = exec_module
        return spec


class Tee:
    def __init__(self, real):
        self.real, self.part = real, ''

    def write(self, text):
        n = self.real.write(text)
        safe(self.copy)(text)
        return n

    def copy(self, text):
        with LOCK:
            *lines, self.part = (self.part + text).split('\n')
            for line in lines:
                if len(line) > 4000 and line.startswith('{'):
                    line = '[%d characters of data]' % len(line)
                if line.strip():
                    log(line)

    def flush(self):
        self.real.flush()

    def __getattr__(self, name):
        return getattr(self.real, name)


@safe
def start():
    if not DIR or STATE['on']:
        return
    for name in ('requests', 'files'):
        os.makedirs(os.path.join(DIR, name), exist_ok=True)
    STATE['on'] = True
    log('=== %s' % ' '.join(getattr(sys, 'orig_argv', sys.argv if hasattr(sys, 'argv') else [])[1:3])[:150])
    sys.stdout, sys.stderr = Tee(sys.stdout), Tee(sys.stderr)
    hooks = {'requests': patch_requests, 'urllib.request': patch_urllib, 'gradio_client': patch_gradio}
    for name in [n for n in hooks if n in sys.modules]:
        hooks.pop(name)(sys.modules[name])
    sys.meta_path.insert(0, Late(hooks))
    atexit.register(finish)


@safe
def finish():
    for call in OPEN:
        if not call.done:
            call.finish(None, 'the process ended before this reply was read')


def summarise(folder):
    rows = {}
    try:
        with open(os.path.join(folder, 'index.jsonl'), encoding='utf-8') as fh:
            for line in fh:
                row = json.loads(line)
                rows.setdefault(row['n'], {}).update(row)
        with open(os.path.join(folder, 'TIMELINE.txt'), encoding='utf-8', errors='replace') as fh:
            warnings = [v.rstrip()[:600] for v in fh if '::warning::' in v or 'Traceback' in v or '::error::' in v]
    except OSError:
        return
    rows = [rows[n] for n in sorted(rows)]
    bad = [r for r in rows if r.get('outcome') not in ('ok', 'accepted')]
    groups = {}
    for r in rows:
        groups.setdefault('%s %s' % (r.get('provider'), r.get('model')), []).append(r.get('outcome'))
    out = ['# Auto reel debug', '%d requests, %d with a problem' % (len(rows), len(bad)), '', '## By model']
    out += ['- %s: %s' % (name, ', '.join('%d %s' % (got.count(o), o) for o in sorted(set(got))))
            for name, got in sorted(groups.items())]
    out += ['', '## Every problem']
    out += ['- #%d %s | %s | %s | `%s`' % (r['n'], r.get('model'), r.get('outcome'),
            ' '.join(str(r.get('why', '')).split())[:300], r.get('file')) for r in bad] or ['None.']
    out += ['', '## Warnings and errors in the log', '```'] + (warnings or ['none']) + ['```', '']
    with open(os.path.join(folder, 'SUMMARY.md'), 'w', encoding='utf-8') as fh:
        fh.write(clean('\n'.join(out)))


if __name__ == '__main__':
    summarise(sys.argv[1])
