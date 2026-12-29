#!/usr/bin/env python3
"""Draws every item of the real asset library inside the real reel page and writes state/library_check.txt.
No model is called.

  python pipeline/check_library.py
"""
import os
import re
import subprocess
import sys
import tempfile
import traceback

# The workflow's "Save the report" step rebases onto main and pushes there, whatever branch it runs on. On any other
# branch: put the committed report back before anything else can fail, and write the new one outside the repository,
# so that step has nothing to commit. The report is still in the run's log.
OFF_MAIN = os.environ.get('GITHUB_REF', 'refs/heads/main') != 'refs/heads/main'
if OFF_MAIN:
    subprocess.run(['git', 'checkout', '-q', 'HEAD', '--', 'state/library_check.txt'],
                   cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))), check=False)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import code_reel_studio  # noqa: E402,F401  (the same imports as a real run)
import code_library as lib  # noqa: E402
import code_reel as cr  # noqa: E402
import code_reel_run as base  # noqa: E402

TIMES = ('dawn', 'day', 'dusk', 'night', 'monsoon', 'sepia')
MOVES = ('push', 'pull', 'left', 'right', 'up', 'tilt', 'shake')
REPORT = os.path.join(tempfile.gettempdir() if OFF_MAIN else os.path.join(lib.ROOT, 'state'), 'library_check.txt')
OUT, FAILS = [], []


def note(text):
    OUT.append(text)
    print(text, flush=True)


def test(call):
    """Scene code that fails if the call throws or changes no pixel."""
    return ('const a=x.getImageData(0,0,1080,1920).data;%s;const b=x.getImageData(0,0,1080,1920).data;let n=0;'
            'for(let i=0;i<a.length;i+=44)if(a[i]!==b[i]||a[i+1]!==b[i+1]||a[i+2]!==b[i+2]){n++}'
            'if(p===.5&&!n)throw new Error("draws nothing")' % call)


def check_groq(index):
    """Groq must get a shorter list that keeps what the request mentions; other providers the full one."""
    full = lib.prompt(index)
    ask = 'A peacock by the river at night with a lantern.'
    body = {'max_tokens': 3000, 'messages': [{'role': 'user', 'content': ask + full}]}
    short = lib.lighten('https://api.groq.com/openai/v1/chat/completions', body, full, index)['messages'][0]['content']
    note('library text: %d characters, for Groq %d' % (len(full), len(short) - len(ask)))
    if len(short) - len(ask) > len(full) * 0.7:
        FAILS.append('the Groq list is not much shorter')
    for word in ('peacock', 'lantern', 'river'):
        if word not in short[len(ask):]:
            FAILS.append('the Groq list lacks ' + word)
    if lib.lighten('https://openrouter.ai/api/v1/chat/completions', body, full, index) is not body:
        FAILS.append('the request to another provider was changed')


def run():
    files, index = lib.load()
    note('files: ' + ', '.join(f[0] for f in files))
    note('items: ' + ', '.join('%s %d' % (k, len(v)) for k, v in index.items()))
    for kind, names in index.items():
        note('%s: %s' % (kind, ' '.join(names)))
        for name in names:
            if cr.clean('"%s"' % name) != '"%s"' % name:
                FAILS.append('%s %s: the code cleaner changes this name' % (kind, name))
    missing = [n for n in sorted(os.listdir(lib.FOLDER)) if n.endswith('.js') and n not in [f[0] for f in files]]
    FAILS.extend('%s: the file does not load' % n for n in missing)
    size = len(cr.API_2D)
    lib.attach(cr)
    note('prompt grows by %d characters' % (len(cr.API_2D) - size))
    note('options listed: ' + lib.options(index))
    check_groq(index)

    with open(os.path.join(base.KITDIR, 'toon.js'), encoding='utf-8') as fh:
        toon = fh.read()
    with open(os.path.join(base.KITDIR, 'polish.js'), encoding='utf-8') as fh:
        polish = fh.read()
    plain = cr.build

    def build(data):
        html = plain(data).replace('const makeKit=', toon + 'const makeKit=', 1)
        return html.replace('\n</script></body>', '\n' + polish + '\n</script></body>', 1)

    cr.build = build
    browser = cr.Browser('2d', 'cartoon-2d')
    calls = []
    for kind, names in index.items():
        for name in names:
            if kind == 'bg':
                calls += ['A.bg("%s",{time:"%s"})' % (name, t) for t in TIMES]
            elif kind == 'fx':
                calls.append('A.fx("%s",{k:p})' % name)
            else:
                calls.append('A.%s("%s",540,1100,2,{})' % (kind, name))
    calls += ['A.who("man",540,1100,2,{pose:"%s"})' % v for v in lib.POSES.split()]
    calls += ['A.who("man",540,1100,2,{face:"%s"})' % v for v in lib.FACES.split()]
    for call in calls:
        err = browser.error('return {}', test(call))
        if re.match(r'\w*Error', err):
            FAILS.append('%s: %s' % (call, err[:200]))
    for move in MOVES:
        err = browser.error('return {}', test('A.cam("%s",p);H.circle(540,800,200,"#fff")' % move))
        if re.match(r'\w*Error', err):
            FAILS.append('camera %s: %s' % (move, err[:200]))
    note('draw calls tested: %d' % len(calls))

    first = {k: list(v)[0] for k, v in index.items()}
    scene = ('A.bg("%(bg)s",{time:"night"});A.cam("push",p);A.who("%(who)s",300,1250,1.8,{});'
             'A.animal("%(animal)s",760,1250,1.8,{});A.thing("%(thing)s",540,900,1+p,{});A.fx("%(fx)s",{p:p});' % first)
    code = cr.check_code(browser, 'return {}')({'code': scene})
    note('sample scene passes the scene test')
    note('sample scene audit: %s' % (browser.page.evaluate('([k,c]) => window.__audit(k,c)', ['return {}', code]) or 'clean'))
    browser.page.evaluate('([k,c]) => window.__sheet(k,c)', ['return {}', code])
    note('picture review sheet renders')

    errors = []
    browser.page.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'Failed to load' not in m.text else None)
    browser.page.on('pageerror', lambda e: errors.append(str(e)))
    browser.html = cr.build({'mode': '2d', 'style': 'cartoon-2d', 'hook': 'जाँच', 'lines': ['एक', 'दो'], 'kit': 'return {}',
                             'scenes': [code, code]})
    browser.page.goto('http://reel.local/index.html')
    browser.page.wait_for_function('window.__ready === true', timeout=60000)
    for r in (0.6, 1.5, 3.6, 5.0):
        browser.page.evaluate('r => window.render(r)', r)
    FAILS.extend('finished page: ' + e[:200] for e in errors[:5])
    note('finished page rendered')


try:
    run()
except BaseException:  # noqa  (the report must say why)
    FAILS.append(traceback.format_exc()[-1500:])
note('FAILURES: %d' % len(FAILS))
for f in FAILS[:60]:
    note('- ' + f)
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
with open(REPORT, 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(OUT) + '\n')
os._exit(1 if FAILS else 0)
