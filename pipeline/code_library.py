"""Plugs the shared asset library (code-video-shorts/library, checked out at cvs/) into 2D code reels: every *.js there is
inlined into the reel page and its item names and options are added to the model prompts. The writers are asked to prefer
it but stay free to draw anything themselves. In the test browser a wrong pose, face, time, camera move or option name is
an error, so the model is asked again. Groq gets a shorter list, only what the request mentions. If the library is missing
or broken, nothing changes."""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.environ.get('CODE_LIBRARY') or os.path.join(ROOT, 'cvs', 'library')
ARGS = ['x', 'H', 'PI', 'FONT', 'now', 'lib']   # what every library file runs with
CALLS = (('bg', 'A.bg(name,{time:"day|night|dusk|dawn|monsoon|sepia"})'), ('who', 'A.who(type,x,feetY,scale,opts)'),
         ('animal', 'A.animal(name,x,y,scale,opts)'), ('thing', 'A.thing(name,x,y,scale,opts)'), ('fx', 'A.fx(name,opts)'))
POSES = 'stand walk run point think cheer shock sit namaste wave carry read'   # as in people.js
FACES = 'happy sad angry wow laugh think'
TIMES = 'dawn day dusk night monsoon sepia'    # as in core.js
MOVES = 'push pull left right up tilt shake'
HOW = ('Options. k is progress 0..1: use k=A.step(p,from,to) to animate. A.who opts {pose,pose2,k,face,flip}, k moves pose '
       'into pose2; pose: %s; face: %s. A.animal and A.thing also take {color,flip}; auto, bus, train, bicycle, cart take '
       '{move:true}; peacock {open:0..1}; crow, frog {hop:true}. Most fx take {x,y,k,color}. Draw the main subject big '
       '(scale 2 to 3.5) and keep labels between y=380 and y=1300.' % (POSES, FACES))
SHORT_HOW = ('k=A.step(p,from,to) animates. A.who opts {pose,face}; pose: %s; face: %s. Main subject scale 2 to 3.5; labels '
             'between y=380 and y=1300.' % (POSES, FACES))
CORE_FX = ('say', 'tag', 'arrow', 'burst')   # always in the short list
# runs the files without drawing, only to collect the item names
LIST = '''const [args,files]=JSON.parse(require('fs').readFileSync(0,'utf8')),lib={},H={clamp:v=>v,R:()=>0,lerp:a=>a},good=[];
for(const [name,src] of files){try{new Function(...args,src)({},H,Math.PI,'serif',()=>0,lib);good.push(name)}catch(e){console.error(name+': '+e.message)}}
console.log(JSON.stringify([good,lib.index()]))'''
# wraps the loaded library; acts only where window.__strict is set (the test browser), never in the finished video
STRICT = '''let __depth=0;
const __inKit=kit=>{if(window.__strict&&kit&&typeof kit==='object')for(const n of Object.keys(kit)){const f=kit[n];
if(typeof f==='function')kit[n]=function(...a){__depth++;try{return f.apply(this,a)}finally{__depth--}}}return kit};
// runs each helper of a new kit once: a wrong name written inside it must be fixed there, not blamed on every scene
window.__kitProbe=code=>{const kit=makeKit(code);try{for(const f of Object.values(kit))if(typeof f==='function'){try{f(540,1000,1)}
catch(e){if(/^unknown (?:pose|face|time|camera move|bg|who|animal|thing|fx) "(?!undefined"|NaN"|-?[\\d.]+")/.test(e.message))return e.message}}
return ''}finally{x.reset()}};
{const A=globalThis.A,[known,poses,faces,times,moves]=%s,
must=(what,v,ok)=>{if(v!=null&&!ok.includes(v))throw new Error('unknown '+what+' "'+v+'". Use one of: '+ok.join(' '))},
keys=(call,o)=>{if(!__depth)for(const k in o)if(!known.includes(k))throw new Error('unknown option "'+k+'" in '+call+', it would be ignored. Use a documented option or draw that part yourself')};
for(const [name,at,check] of [['who',4,o=>{must('pose',o.pose,poses);must('pose',o.pose2,poses);must('face',o.face,faces)}],['animal',4],['thing',4],['bg',1,o=>must('time',o.time,times)],['fx',1]]){
const plain=A&&A[name];if(plain)A[name]=(...a)=>{if(window.__strict){const o=a[at]||{};keys('A.'+name,o);if(check)check(o)}return plain(...a)}}
const cam=A&&A.cam;if(cam)A.cam=(...a)=>{if(window.__strict)must('camera move',a[0],moves);return cam(...a)}}
'''


def load():
    """([(file, source)], {kind: {name: note}}) with core.js first."""
    names = sorted((n for n in os.listdir(FOLDER) if n.endswith('.js')), key=lambda n: (n != 'core.js', n))
    files = []
    for name in names:
        with open(os.path.join(FOLDER, name), encoding='utf-8') as fh:
            files.append((name, fh.read()))
    run = subprocess.run(['node', '-e', LIST], input=json.dumps([ARGS, files]), capture_output=True, text=True,
                         timeout=60, check=True)
    if run.stderr.strip():
        print('[library] skipped:', run.stderr.strip()[:300], flush=True)
    good, index = json.loads(run.stdout)
    return [f for f in files if f[0] in good], index


def known_options(files):
    """Every option name the library reads or documents. Deliberately generous: a valid call must never be refused."""
    source = '\n'.join(src for _, src in files)
    found = set(re.findall(r'\.([A-Za-z_]\w*)', source)) | {'alpha', 'rot', 'flip', 'seed', 'tint'}
    for group in re.findall(r'\{([\w\s,:.]*)\}', source):   # destructuring and the {..} in item notes
        found.update(part.split(':')[0].strip() for part in group.split(','))
    return sorted(n for n in found if n)


def script(files):
    def js(value):
        return json.dumps(value).replace('<', '\\u003c')
    loader = ('const __lib={};for(const [n,s] of %s){try{new Function(...%s,s)(x,H,PI,FONT,()=>NOW,__lib)}'
              'catch(e){console.error("library "+n+": "+e.message)}}\n' % (js(files), js(ARGS)))
    return loader + STRICT % js([known_options(files), POSES.split(), FACES.split(), TIMES.split(), MOVES.split()])


def options(index):
    """'name{...}' for every animal, object and effect whose note lists its options."""
    found = []
    for kind in ('animal', 'thing', 'fx'):
        for name, note in index.get(kind, {}).items():
            m = re.search(r'\{.*\}', note)
            if m and m.group(0) != '{color}':
                found.append(name + m.group(0))
    return ' '.join(found)


def mentioned(name, text):
    return re.search(r'\b%s(?:e?s)?\b' % name.replace('_', '[ _]'), text, re.I) is not None


def prompt(index, text=None):
    """Names and options only. * marks an item whose origin is its centre. With text (for Groq): every background and
    character, but only the animals, objects and effects that the text mentions."""
    if text is not None:
        index = {kind: items if kind in ('bg', 'who') else
                 {n: note for n, note in items.items() if mentioned(n, text) or (kind == 'fx' and n in CORE_FX)}
                 for kind, items in index.items()}
    lines = ['%s: %s' % (call, ' '.join(n + ('*' if '(centre)' in note else '') for n, note in index[kind].items()))
             for kind, call in CALLS if index.get(kind)]
    intro = ('\nREADY-MADE LIBRARY (object A, already loaded). Prefer it: use a library item wherever one fits (background, '
             'characters, animals, objects, effects), in the shared kit too. It is a help, not a limit: when the story needs '
             'something the list does not have, or an action or detail an item cannot show, draw and animate it yourself in '
             'code, and mix both freely. Call only these library names. Origin is the bottom centre (* = centre), about '
             '200px tall at scale 1. Call A.bg first, then A.cam("push"|"pull"|"left"|"right"|"up"|"tilt"|"shake",p).\n'
             if text is None else
             '\nLIBRARY (object A, loaded): prefer these wherever one fits, and draw anything else yourself. Only these '
             'library names. Origin bottom centre (* = centre), 200px at scale 1. A.bg first, then '
             'A.cam("push"|"pull"|"left"|"right",p).\n')
    return intro + '\n'.join(lines) + '\n' + (HOW if text is None else SHORT_HOW) + '\n' + options(index)


def lighten(url, body, full, index):
    """Groq counts prompt plus answer against a small per-minute limit: it gets the short list."""
    if 'api.groq.com' not in url:
        return body
    body = dict(body, messages=list(body['messages']))
    for i, message in enumerate(body['messages']):
        text = message['content']
        if isinstance(text, str) and full in text:
            new = text.replace(full, prompt(index, text.replace(full, '')))
            body['messages'][i] = dict(message, content=new)
            # if the long prompt had cut the answer room (auto_generate.ask), give that room back
            if body.get('max_tokens') == max(2500, 7800 - len(text) // 3):
                body['max_tokens'] = max(2500, 7800 - len(new) // 3)
    return body


def strict_browser(cr):
    """Every test browser, also a reopened one, refuses wrong names."""
    plain = cr.Browser.open

    def opened(self):
        plain(self)
        self.page.evaluate('window.__strict=true')

    cr.Browser.open = opened


def check_kits(cr):
    """A new shared kit (kit=None) also has its helpers run once, so the model that wrote a wrong name is told."""
    plain = cr.check_code

    def check_code(browser, kit=None):
        run = plain(browser, kit)
        if kit is not None:
            return run

        def check(d):
            from playwright.sync_api import TimeoutError as Slow
            code = run(d)
            try:
                found = browser.page.wait_for_function('c => ({e: window.__kitProbe ? window.__kitProbe(c) : ""})',
                                                       arg=code, timeout=30000).json_value()['e']
            except Slow:
                browser.browser.close()
                browser.open()
                raise ValueError('a shared kit function takes too long to run; make it much lighter')
            if found:
                raise ValueError('inside a shared kit function: ' + found)
            return code
        return check

    cr.check_code = check_code


def attach(cr):
    try:
        files, index = load()
        if not any(index.values()):
            raise ValueError('no items')
    except Exception as ex:  # noqa
        print('[library] not used |', str(ex)[:200], flush=True)
        return
    plain, code = cr.build, script(files)

    def build(data):
        html = plain(data)
        if data.get('mode') == '3d':
            return html
        return html.replace('const makeKit=code=>', code + 'const makeKit=code=>__inKit(__rawKit(code)),__rawKit=code=>', 1)

    cr.build = build
    strict_browser(cr)
    check_kits(cr)
    full = prompt(index)
    cr.API_2D += full
    import code_reel_run as base
    send = base.stream
    base.stream = lambda url, key, body: send(url, key, lighten(url, body, full, index))
    print('[library] %d items loaded' % sum(map(len, index.values())), flush=True)
