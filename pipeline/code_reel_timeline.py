"""TIMELINE.txt of a code reels debug folder (see code_reel_debug.py): the whole run in one file, in the order it
happened. It is the timed log, with each request's full input where it was sent and its full reply, thinking and
errors where it ended.

  python pipeline/code_reel_timeline.py DIR
"""
import glob
import os
import re
import sys

LINE = re.compile(r'\d\d:\d\d:\d\d (?:#(\d+) (sent|ended|REJECTED) \|)?')


def read(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as fh:
            return fh.read()
    except OSError:
        return ''


def split(text, heading, last=False):
    """(what stands before the heading, what follows it)"""
    mark = '\n\n=== %s ===\n' % heading
    at = text.rfind(mark) if last else text.find(mark)
    return (text, '') if at < 0 else (text[:at], text[at + len(mark):])


def request(folder, n):
    found = glob.glob(os.path.join(folder, 'requests', '%04d-*.txt' % n))
    rest = read(found[0]) if found else ''
    part = {}
    rest, part['thinking'] = split(rest, 'THINKING', True)
    rest, part['reply'] = split(rest, 'REPLY', True)
    rest, part['input'] = split(rest, 'INPUT SENT')
    rest, part['benched'] = split(rest, 'MODELS BENCHED WHEN THIS WAS SENT')
    rest, part['errors'] = split(rest, 'ERRORS')
    rest, part['checks'] = split(rest, 'CHECKS BY THE PIPELINE')
    part['head'] = dict(row.split(': ', 1) for row in rest.split('\n') if ': ' in row)
    return part


def block(title, text):
    text = (text or '').strip('\n')
    return '----- %s -----\n%s\n' % (title, text) if text else ''


def facts(head, names):
    return ' | '.join('%s: %s' % (k, head[k]) for k in names if head.get(k) not in (None, '', 'None'))


def sent(n, p):
    return (facts(p['head'], ('address', 'settings')) + '\n'
            + block('#%d models benched at this moment' % n, p['benched'])
            + block('#%d INPUT' % n, p.get('input')))


def ended(n, p):
    names = ('HTTP status', 'seconds', 'first output after (s)', 'finish reason', 'usage', 'reply headers')
    return (facts(p['head'], names) + '\n'
            + (block('#%d REPLY' % n, p['reply']) or '----- #%d: no reply text -----\n' % n)
            + block('#%d THINKING' % n, p['thinking'])
            + block('#%d ERRORS' % n, p['errors']))


def build(folder):
    log = read(os.path.join(folder, 'console.log'))
    if not log:
        return ''
    out = ['The whole run in the order it happened. #n is the request number: requests that ran at the same time '
           'are mixed, so follow the number.\n\n']
    waiting, later = set(), ''
    for line in log.rstrip('\n').split('\n'):
        m = LINE.match(line)
        if m and later:     # after the lines that continue the rejection
            out.append(later)
            later = ''
        out.append(line + '\n')
        if m and m.group(1):
            n, kind = int(m.group(1)), m.group(2)
            p = request(folder, n)
            if kind == 'sent':
                waiting.add(n)
                out.append(sent(n, p) + '\n')
            elif kind == 'ended':
                waiting.discard(n)
                out.append(ended(n, p) + '\n')
            elif len(p['checks']) > 300:    # the log line holds only the start of a long reason
                later = block('#%d FULL REASON' % n, p['checks'])
    out.append(later)
    for n in sorted(waiting):
        out.append('\nThe run stopped before request #%d finished.\n%s'
                   % (n, block('#%d ERRORS' % n, request(folder, n)['errors'])))
    return ''.join(out)


if __name__ == '__main__':
    text = build(sys.argv[1])
    if text:
        with open(os.path.join(sys.argv[1], 'TIMELINE.txt'), 'w', encoding='utf-8') as fh:
            fh.write(text)
