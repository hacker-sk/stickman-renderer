"""Plugs the shared asset library (code-video-shorts/library, checked out at cvs/) into 2D code reels: every *.js there is
inlined into the reel page and its item names and options are added to the model prompts. Groq gets a shorter list, only
what the request mentions. If the library is missing or broken, nothing changes."""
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


def script(files):
    def js(value):
        return json.dumps(value).replace('<', '\\u003c')
    return ('const __lib={};for(const [n,s] of %s){try{new Function(...%s,s)(x,H,PI,FONT,()=>NOW,__lib)}'
            'catch(e){console.error("library "+n+": "+e.message)}}\n' % (js(files), js(ARGS)))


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
    intro = ('\nREADY-MADE LIBRARY (object A, already loaded). When an item fits, call it instead of drawing your own, in the '
             'shared kit too: never redraw a listed item. Use only these names. Origin is the bottom centre (* = centre), about '
             '200px tall at scale 1. Call A.bg first, then A.cam("push"|"pull"|"left"|"right"|"up"|"tilt"|"shake",p).\n'
             if text is None else
             '\nLIBRARY (object A, loaded): call these instead of drawing them, only these names. Origin bottom centre '
             '(* = centre), 200px at scale 1. A.bg first, then A.cam("push"|"pull"|"left"|"right",p).\n')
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
        return html if data.get('mode') == '3d' else html.replace('const makeKit=', code + 'const makeKit=', 1)

    cr.build = build
    full = prompt(index)
    cr.API_2D += full
    import code_reel_run as base
    send = base.stream
    base.stream = lambda url, key, body: send(url, key, lighten(url, body, full, index))
    print('[library] %d items loaded' % sum(map(len, index.values())), flush=True)
