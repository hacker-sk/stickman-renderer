"""Plugs the shared asset library (code-video-shorts/library, checked out at cvs/) into 2D code reels: every *.js there is
inlined into the reel page and its item names and options are added to the model prompts. Every request points to it first
(drawing rules, example scene, storyboard, shared kit, repair round), and the writers stay free to draw what it lacks. In the test browser a wrong pose, face, time, camera move or option name is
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
       '{move:true}; peacock {open:0..1}; crow, frog {hop:true}. Most fx take {x,y,k,color}. Draw the main subject big, '
       'about 450 to 800px: for a library person that is scale 1.2 to 1.8, for a library animal or object about 2 to 3. '
       'These numbers are not for K or your own drawings, which are often that large at scale 1. Keep labels between y=380 and y=1300.' % (POSES, FACES))
SHORT_HOW = ('k=A.step(p,from,to) animates. A.who opts {pose,face}; pose: %s; face: %s. Main subject 450 to 800px: library person scale 1.2 to '
             '1.8, library animal or object 2 to 3 (not for your own drawings); labels between y=380 and y=1300.' % (POSES, FACES))
CORE_FX = ('say', 'tag', 'arrow', 'burst')   # always in the short list
# base drawing rules that steered writers away from the library: (old, new)
SWAPS = (('H.sky(topColor,bottomColor) full background, call it first',
          'H.sky(topColor,bottomColor) plain gradient: call it first only when no A.bg place fits, else call A.bg first'),
         ('H.person(x,feetY,scale,', 'Only when no A.who type fits: H.person(x,feetY,scale,'),
         ('T.guy(x,feetY,scale,', 'Only when no A.who type fits: T.guy(x,feetY,scale,'))
# the same for the example scene that the writers copy from
EXAMPLE_SWAPS = (("H.sky('#0b3954','#087e8b');", "A.bg('lab',{time:'night'});"),
                 ("T.hills(1210,'#06283d',60,t*8);\n", ''),
                 ("T.guy(190,1300,.8,", "A.who('man',230,1300,1,"),
                 (",color:'#f4a259'});\nT.arrow", "});\nT.arrow"))
# how each writer words its request for the shared kit and for the storyboard
KIT_ASK = ('Write only the body of function(x,H) that returns', 'KIT is the body of function(x,H)')
BOARD_ASK = ('Plan it completely, write NO code.', 'Storyboard every line.', 'Storyboard ONLY lines')
OLD_SCOPE = 'for every character, object and background in the kit'
NEW_SCOPE = 'only for the characters, objects and backgrounds in the kit that the ready-made library (object A) lacks'
KIT_RULE = ('\nWrite no kit function for a background, character, animal, object or effect that the library (object A) has, even '
            'if the design lists it: scenes call A.bg, A.who, A.animal, A.thing or A.fx for those. Do write your own for what '
            'is missing, or for a look or action that a library item cannot show. If nothing is missing, the code is: return {}')
KINDS = (('bg', 'places'), ('who', 'people'), ('animal', 'animals'), ('thing', 'objects'), ('fx', 'effects'))
# the test browser's scene audit also asks about a hand-drawn background or person, in the writing round only (the first
# picture sheet ends it), so a repaired scene is never turned down for keeping its own drawing
HINTS = r'''() => {const audit=window.__audit,sheet=window.__sheet;if(!audit||!sheet)return;let writing=true;
window.__sheet=(k,c)=>{writing=false;return sheet(k,c)};
window.__audit=(k,c)=>{const found=audit(k,c),more=[];
if(writing&&!c.includes('A.bg(')&&c.includes('H.sky('))more.push('it paints its own background: call A.bg if a library place fits this scene, keep yours only if none does');
if(writing&&!c.includes('A.who(')&&/\b(T\.guy|H\.person)\(/.test(c))more.push('it draws its own person: call A.who if a library type fits, keep yours only if none does');
return found.concat(more)}}'''
# runs the files without drawing, only to collect the item names
LIST = '''const [args,files]=JSON.parse(require('fs').readFileSync(0,'utf8')),lib={},H={clamp:v=>v,R:()=>0,lerp:a=>a},good=[];
for(const [name,src] of files){try{new Function(...args,src)({},H,Math.PI,'serif',()=>0,lib);good.push(name)}catch(e){console.error(name+': '+e.message)}}
console.log(JSON.stringify([good,lib.index()]))'''
# wraps the loaded library; acts only where window.__strict is set (the test browser), never in the finished video
STRICT = '''let __depth=0;
const __inKit=kit=>{if(window.__strict&&kit&&typeof kit==='object')for(const n of Object.keys(kit)){const f=kit[n];
if(typeof f==='function')kit[n]=function(...a){__depth++;try{return f.apply(this,a)}finally{__depth--}}}return kit};
// runs each helper of a new kit once: a wrong name written inside it must be fixed there, not blamed on every scene
window.__kitNames=code=>{try{return Object.keys(makeKit(code)||{})}finally{x.reset()}};
window.__kitProbe=code=>{const kit=makeKit(code);try{for(const f of Object.values(kit))if(typeof f==='function'){try{f(540,1000,1)}
catch(e){if(/^unknown (?:pose|face|time|camera move|bg|who|animal|thing|fx) "(?!undefined"|NaN"|-?[\\d.]+")/.test(e.message))return e.message}}
return ''}finally{x.reset()}};
{const A=globalThis.A,[known,poses,faces,times,moves]=%s,
must=(what,v,ok)=>{if(v!=null&&!ok.includes(v))throw new Error('unknown '+what+' "'+v+'". Use one of: '+ok.join(' '))},
keys=(call,o)=>{if(!__depth)for(const k in o)if(!known.includes(k)&&!(call==='A.fx'&&k==='background'))throw new Error('unknown option "'+k+'" in '+call+', it would be ignored. Use a documented option or draw that part yourself')};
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


def swapped(text, swaps):
    for old, new in swaps:
        text = text.replace(old, new)
    return text


def short(index, text):
    """Every place and person, but only the animals, objects and effects that the text mentions."""
    return {kind: items if kind in ('bg', 'who') else
            {n: note for n, note in items.items() if mentioned(n, text) or (kind == 'fx' and n in CORE_FX)}
            for kind, items in index.items()}


def plan(index, text=None):
    """For the storyboard, which otherwise never hears of the library."""
    shown = index if text is None else short(index, text)
    lists = '; '.join('%s: %s' % (label, ' '.join(shown[kind])) for kind, label in KINDS if shown.get(kind))
    return ('\nREADY-MADE LIBRARY, already drawn well (%s). Build each scene from these wherever one fits and write its '
            'exact name in the layout; for a person pick the closest type. Plan for the shared kit only what is not listed. '
            'Invent anything else the story needs: the list must not limit your ideas.\n' % lists)


def redrawn(names, index):
    """Kit function names that are just a library item again, as (name, library call)."""
    have = {n.replace('_', ''): 'A.%s("%s")' % (kind, n) for kind, items in index.items() for n in items}
    found = []
    for name in names:
        key = re.sub(r'^draw_?', '', name, flags=re.I).replace('_', '').lower()
        for k in (key, key[:-1] if key.endswith('s') else key, key[:-2] if key.endswith('es') else key):
            if k in have:
                found.append((name, have[k]))
                break
    return found


def usage(scenes):
    text = '\n'.join(scenes)
    used = sum(1 for s in scenes if re.search(r'\bA\.(?:bg|who|animal|thing|fx)\(', s))
    count = ', '.join('%s %d' % (label, len(re.findall(r'\bA\.%s\(' % kind, text))) for kind, label in KINDS)
    return 'library used in %d of %d scenes as written | %s' % (used, len(scenes), count)


def report(scenes, state):
    """One line in the log and the run summary, so that a skipped library is seen at once."""
    line = '%s | storyboard told: %s, kit told: %s' % (usage(scenes), 'yes' if state.get('board') else 'no',
                                                     'yes' if state.get('kit_told') else 'no')
    print('[library] ' + line, flush=True)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as fh:
            fh.write('### Library\n\n%s\n' % line)


def steered(url, body, index, state):
    """The example scene, the storyboard and the shared kit requests are pointed to the library too."""
    groq, messages, added = 'api.groq.com' in url, [], 0
    state['kit'] = False
    for message in body['messages']:
        text = message['content']
        if isinstance(text, str):
            new = swapped(text, EXAMPLE_SWAPS)
            if any(mark in text for mark in KIT_ASK):
                state['kit_told'] = True
                state['kit'] = KIT_ASK[0] in text   # a kit of its own, not a whole film
                new = new.replace(OLD_SCOPE, NEW_SCOPE) + KIT_RULE
            elif any(mark in text for mark in BOARD_ASK) and 'Use mode "3d".' not in text:
                state['board'] = True
                new += plan(index, text if groq else None)
            added += len(new) - len(text)
            message = dict(message, content=new)
        messages.append(message)
    body = dict(body, messages=messages)
    if groq and added > 0 and body.get('max_tokens', 0) > 2500:
        body['max_tokens'] = max(2500, body['max_tokens'] - added // 3)
    return body


def prompt(index, text=None):
    """Names and options only. * marks an item whose origin is its centre. With text (for Groq): every background and
    character, but only the animals, objects and effects that the text mentions."""
    if text is not None:
        index = short(index, text)
    lines = ['%s: %s' % (call, ' '.join(n + ('*' if '(centre)' in note else '') for n, note in index[kind].items()))
             for kind, call in CALLS if index.get(kind)]
    intro = ('\nREADY-MADE LIBRARY (object A, already loaded). Prefer it: use a library item wherever one fits (background, '
             'characters, animals, objects, effects), in the shared kit too. It is a help, not a limit: when the story needs '
             'something the list does not have, or an action or detail an item cannot show, draw and animate it yourself in '
             'code, and mix both freely. Do not redraw what the list has without such a reason. Call only these library names. Origin is the bottom centre (* = centre). At scale 1 '
             'a person is about 450px tall and an animal or object about 250px (some are half or double that). Call A.bg first, then A.cam("push"|"pull"|"left"|"right"|"up"|"tilt"|"shake",p).\n'
             if text is None else
             '\nLIBRARY (object A, loaded): prefer these wherever one fits, and draw anything else yourself. Only these '
             'library names. Origin bottom centre (* = centre); at scale 1 a '
             'person is ~450px tall, an animal or object ~250px. A.bg first, then '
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
    """Every test browser, also a reopened one, refuses wrong names and asks about hand-drawn library things."""
    plain = cr.Browser.open

    def opened(self):
        plain(self)
        self.page.evaluate('window.__strict=true')
        self.page.evaluate(HINTS)

    cr.Browser.open = opened


def check_kits(cr, index, state):
    """A new shared kit (kit=None) also has its helpers run once, so the model that wrote a wrong name is told. An empty
    kit is right when the library has it all. A kit that draws library items again is questioned once, then accepted."""
    plain = cr.check_code

    def check_code(browser, kit=None):
        run = plain(browser, kit)
        if kit is not None:
            return run

        def check(d):
            from playwright.sync_api import TimeoutError as Slow
            if cr.clean(d.get('code')).rstrip(';') == 'return {}':
                return 'return {}'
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
            if state.get('kit') and not state.get('asked'):   # not for a whole-film answer
                wrong = redrawn(browser.page.evaluate('c => window.__kitNames(c)', code), index)
                if wrong:
                    state['asked'] = True
                    raise ValueError('the kit redraws what the library already has: %s. Remove those functions, the scenes '
                                     'will call the library. Keep one only if the story needs what the library item cannot '
                                     'show, and name it after that difference.' % ', '.join('%s is %s' % w for w in wrong[:8]))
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
    plain, code, state = cr.build, script(files), {}

    def build(data):
        html = plain(data)
        if data.get('mode') == '3d':
            return html
        if len(data.get('scenes') or []) > 1:   # the finished reel, not the test page
            report(data['scenes'], state)
        return html.replace('const makeKit=code=>', code + 'const makeKit=code=>__inKit(__rawKit(code)),__rawKit=code=>', 1)

    cr.build = build
    strict_browser(cr)
    check_kits(cr, index, state)
    full = prompt(index)
    import code_reel_run as base
    cr.API_2D = swapped(cr.API_2D, SWAPS) + full
    base.TOON_API = swapped(base.TOON_API, SWAPS)
    send = base.stream
    base.stream = lambda url, key, body: send(url, key, steered(url, lighten(url, body, full, index), index, state))
    print('[library] %d items loaded' % sum(map(len, index.values())), flush=True)
