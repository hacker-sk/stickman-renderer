"""Main path of the 2D code reel, installed by code_reel_probe.py.
1. The storyboard names the exact library items of every scene; custom drawings are made only for what is missing.
2. Each custom drawing is looked at before any scene uses it.
3. One request per scene, on every NVIDIA key and OpenRouter at the same time.
4. Groq never writes code: it looks at each rendered scene, and weak scenes are written again.
If this path fails, the older step-by-step path runs."""
import json
import os
import random
import re
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

import code_reel_chain as chain
import code_reel_quality as q
import code_reel_review as review

TRIES = 3                    # rejected answers allowed for one piece of work
OR_PER_RUN = int(os.environ.get('OPENROUTER_PER_RUN') or 8)   # free OpenRouter allows 50 a day
GOOD = 7                     # a scene scoring below this is written again
ROUNDS = 2
REWRITES = 6                 # per reel, weakest first: each one costs a Groq review from a small daily allowance
SOFT = ('too static', 'too plain')   # accepted on the second try: the picture review judges better than these
FIRST_TRIES = 60 * 60        # seconds after which no new rewrite round starts

# runs inside the reel page before the other page fixes: readable text, no washed-out glow
PAGE = r'''// code_reel_parallel.py
{const fill=x.fillText.bind(x);
H.glow=(a,b,r,c='#ffd27a')=>{if(!(r>0))return;const R=Math.min(r,170),g=x.createRadialGradient(a,b,0,a,b,R);
 g.addColorStop(0,c);g.addColorStop(1,'transparent');x.save();x.globalAlpha*=.35;x.fillStyle=g;x.fillRect(a-R,b-R,2*R,2*R);x.restore()};
x.fillText=(s,a,b,w)=>{const c=String(x.fillStyle),m=c.match(/^#(..)(..)(..)/),v=m?m.slice(1).map(n=>parseInt(n,16)):(c.match(/[\d.]+/g)||[0,0,0]).map(Number);
 const light=.299*v[0]+.587*v[1]+.114*v[2]>140,size=+(x.font.match(/([\d.]+)px/)||[0,40])[1];
 x.save();x.lineJoin='round';x.lineWidth=size*.14;x.strokeStyle=light?'rgba(26,18,36,.85)':'rgba(255,255,255,.8)';
 if(w===undefined){x.strokeText(s,a,b);x.restore();fill(s,a,b)}else{x.strokeText(s,a,b,w);x.restore();fill(s,a,b,w)}};}
// the name of a custom drawing that paints (almost) nothing, or ''
window.__blankKit=code=>{const strict=window.__strict;window.__strict=false;
 const painted=()=>{const d=x.getImageData(0,0,1080,1920).data;let n=0;for(let i=3;i<d.length;i+=64)if(d[i]>40)n++;return n};
 try{for(const [name,f] of Object.entries(makeKit(code)||{})){if(typeof f!=='function')continue;let most=0;
   for(const t of [1,3]){x.reset();x.save();f(540,960,1,t);most=Math.max(most,painted())}
   if(most<150)return name}return ''}catch(e){return ''}finally{window.__strict=strict;x.reset()}};'''

API = '''Canvas 1080x1920. x is the 2D context. t = seconds since this line began, p = 0..1 progress of the line.
H.circle(x,y,r,color) H.rect(x,y,w,h,color,radius) H.ellipse(x,y,rx,ry,color,rot) H.line(x1,y1,x2,y2,color,width) H.poly([[x,y],..],color) H.text(s,x,y,size,color) H.lerp(a,b,k) H.clamp(v,a,b) H.R(i)
T=H.T: T.seg(p,a,b) 0..1 progress between p=a and p=b; T.ease(k); T.back(k) overshoot pop; T.at(x,y,scale,rot,()=>{}) draw a moved group; T.arrow(x1,y1,x2,y2,k,color,width); T.label(text,x,y,k,color,background)
A.bg(place,{time}) background, always first. A.cam("push"|"pull",p,0.5) right after it. A.step(p,a,b) = 0..1.
A.who(type,x,feetY,scale,{pose,pose2,k,face,flip}) people are about 450px tall at scale 1. pose: %s. face: %s.
A.animal / A.thing(name,x,y,scale,{color,flip}) (x,y) = bottom centre, or the centre for items marked (centre).
A.fx(name,{x,y,k,color,...})'''

EXAMPLE = '''const T=H.T,come=T.ease(T.seg(p,.05,.45)),grow=T.ease(T.seg(p,.5,.9));
A.bg('room',{time:'day'});
A.cam('push',p,.5);
A.who('woman',H.lerp(-150,290,come),1290,1.6,{pose:come<1?'walk':'point',face:'happy'});
A.thing('brain',750,850,1.3+.7*grow,{glow:p>.55});
A.fx('flow',{from:[420,900],to:[660,850],k:A.step(p,.45,.9)});
A.fx('tag',{text:'हर छुअन',x:540,y:430,k:A.step(p,.6,.75)});'''

RULES = '''RULES
- One main subject, LARGE (500 to 800px), centred near x=540, y=850. At most two supporting items, smaller, not covering it.
- The viewer must understand the line with the sound off: show the cause, then the change, in 2 or 3 timed beats with T.seg and T.ease. Small idle motion with t.
- Use the library calls given above. Never redraw by hand something they draw.
- No decoration made of random circles, lines or rectangles. No H.glow.
- At most 2 labels of 1 to 3 words, size 48 or more, never on a face or on each other, inside x 80..1000.
- Everything stays inside y 260..1340. People and objects stand on the ground near y=1290 or are clearly floating.
- 20 to 50 lines. Declare every variable. No while loops, no Math.random, no comments.'''


class Lane:
    def __init__(self, url, keys, model):
        self.url, self.key, self.models = url, keys, list(model)
        self.busy, self.free_at, self.faults, self.dead, self.cap = False, 0.0, 0, False, 32000

    @property
    def model(self):
        return self.models[0]

    def fail(self, seconds=60, drop=False):
        self.faults += 1
        self.free_at = time.time() + seconds
        if drop or self.faults >= 3:
            self.faults = 0
            self.models.pop(0)
            self.dead = not self.models


class Writers:
    """Several requests at the same time. Only the network call runs in a thread; answers are checked in the main one."""

    def __init__(self, base, ag, orm):
        self.base, self.ag, self.orm, self.used = base, ag, orm, 0
        e = os.environ.get
        self.lanes = [Lane(chain.NVIDIA, e(n), [chain.MAIN]) for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3')
                      if e(n) and (e(n), chain.MAIN) not in ag.DEAD]
        if e('OPENROUTER_API_KEY') and orm.MODELS:
            self.lanes.append(Lane(orm.URL, e('OPENROUTER_API_KEY'), orm.MODELS))
        if not self.lanes:
            raise SystemExit('no writer key: add NVIDIA_API_KEY or OPENROUTER_API_KEY')

    def send(self, lane, model, prompt, size):
        body = {'model': model, 'temperature': 0.6, 'max_tokens': size, 'messages': [{'role': 'user', 'content': prompt}]}
        if 'openrouter' in lane.url:
            body['reasoning'] = {'effort': 'high'}
        r, text = self.base.stream(lane.url, lane.key, body)
        return r.status_code, text if r.status_code < 400 else r.text[:200]

    def open_lanes(self):
        for w in self.lanes:   # models that another part of the run found dead
            while w.models and (w.key, w.model) in self.ag.DEAD:
                w.models.pop(0)
            w.dead = not w.models
        return [w for w in self.lanes if not w.dead and not ('openrouter' in w.url and self.used >= OR_PER_RUN)]

    def free_at(self, lane):
        return max(lane.free_at, self.ag.COOL.get((lane.key, lane.model), 0))

    def run(self, tasks, after=None):
        """tasks: {name: (prompt, parse(text, tries), size)}. Returns {name: parsed answer} for those that worked.
        after(name, answer) is called in the main thread as soon as one is accepted."""
        queue = [[name, 0, ''] for name in tasks]
        done, running = {}, {}
        with ThreadPoolExecutor(max_workers=len(self.lanes)) as pool:
            while queue or running:
                if self.base.UNTIL[0] and time.time() > self.base.UNTIL[0]:
                    print('[parallel] out of time', flush=True)
                    break
                for lane in self.open_lanes():
                    if queue and not lane.busy and self.free_at(lane) <= time.time():
                        item = queue.pop(0)
                        prompt, _, size = tasks[item[0]]
                        lane.busy = True
                        self.used += 'openrouter' in lane.url
                        print('[parallel] %s | %s' % (item[0], lane.model), flush=True)
                        running[pool.submit(self.send, lane, lane.model, prompt + item[2], min(size, lane.cap))] = (lane, item)
                if not running:
                    alive = self.open_lanes()
                    if not alive:
                        break
                    time.sleep(min(30.0, max(1.0, min(self.free_at(w) for w in alive) - time.time())))
                    continue
                for future in wait(running, timeout=5, return_when=FIRST_COMPLETED)[0]:
                    lane, item = running.pop(future)
                    lane.busy = False
                    name = item[0]
                    try:
                        code, text = future.result()
                    except Exception as ex:  # noqa
                        print('[parallel] %s: no reply | %s' % (name, str(ex)[:150]), flush=True)
                        # the guard remembers a broken pair for the run: move on from it, unless it is only resting
                        lane.fail(30, drop=not str(ex).startswith('skipped') or self.free_at(lane) <= time.time())
                        queue.insert(0, item)
                        continue
                    if code >= 400:
                        print('[parallel] %s: HTTP %s | %s' % (name, code, text[:150]), flush=True)
                        gone = code in (401, 402, 403, 404, 410) or (code == 429 and bool(self.ag.DAILY.search(text)))
                        if code == 400 and lane.cap > 16000:
                            lane.cap = 16000     # this host allows a shorter answer
                        else:
                            lane.fail(65 if code == 429 else 130, drop=gone)
                        queue.insert(0, item)
                        continue
                    lane.faults = 0
                    try:
                        done[name] = tasks[name][1](text.split('</think>')[-1], item[1])
                        print('[parallel] accepted: %s | %d characters' % (name, len(text)), flush=True)
                        if after:
                            after(name, done[name])
                    except Exception as ex:  # noqa
                        print('[parallel] rejected: %s | %s' % (name, str(ex)[:250]), flush=True)
                        item[1] += 1
                        item[2] = '\n\nThe last answer was rejected: %s. Fix that and give the full answer again.' % str(ex)[:300]
                        if item[1] < TRIES:
                            queue.append(item)
        return done


def catalogue(index):
    """The library with what each item is, for the storyboard."""
    lines = ['bg (places): ' + ' '.join(index.get('bg', {}))]
    for kind, label in (('who', 'people'), ('animal', 'animals'), ('thing', 'objects'), ('fx', 'effects')):
        lines.append('%s (%s): %s' % (kind, label, '; '.join('%s = %s' % (n, note.split(';')[0][:60])
                                                            for n, note in index.get(kind, {}).items())))
    return '\n'.join(lines)


def check_board(total, index, as_json, sounds):
    def parse(text, tries=0):
        d = as_json(text)
        scenes, custom = d.get('scenes'), {}
        for c in d.get('custom') or []:
            name = re.sub(r'\W', '_', str(c.get('name') or '')).strip('_')
            if name and c.get('what') and len(custom) < 4:
                custom[name] = str(c['what'])[:250]
        if not isinstance(scenes, list) or len(scenes) != total:
            raise ValueError('scenes must have exactly %d items' % total)
        for n, s in enumerate(scenes, 1):
            if not isinstance(s, dict) or not s.get('idea') or not s.get('motion'):
                raise ValueError('scene %d needs idea and motion' % n)
            if s.get('bg') not in index.get('bg', {}):
                if tries:
                    s['bg'] = 'room'
                else:
                    raise ValueError('scene %d: bg must be one of: %s' % (n, ' '.join(index.get('bg', {}))))
            good = []
            for a in s.get('assets') or []:
                kind, _, name = str(a).partition(':')
                kind, name = kind.strip(), name.strip()
                if (kind == 'custom' and name in custom) or name in index.get(kind, {}):
                    good.append((kind, name))
                elif tries < 1:
                    raise ValueError('scene %d: "%s" is not in the library or in custom' % (n, a))
            if not good:
                raise ValueError('scene %d needs assets, each written as kind:name' % n)
            s['assets'] = good[:5]
            s['sfx'] = [c for c in s.get('sfx') or [] if isinstance(c, dict) and c.get('sound') in sounds][:2]
        return {'scenes': scenes, 'custom': custom}
    return parse


def board_prompt(story, numbered, total, index, sounds):
    return ('You direct an animated vertical reel drawn with code. Storyboard each line. Write no code.\n'
            'Topic: %s\nNarration, one scene per line:\n%s\n\nREADY-MADE LIBRARY (already drawn well):\n%s\n\n'
            'Build every scene from library items. Choose the item whose meaning is closest (a phone, a brain, a baby, a '
            'clock, a flow of dots...). Only when the story truly needs a thing that nothing in the library can stand for, '
            'define it once in "custom" (at most 4, concrete objects with a clear shape, never abstract ideas).\n'
            'Each scene has one clear visual idea that shows exactly what its line says; neighbouring scenes differ in place, '
            'subject or size; a comparison shows both sides.\n'
            'Reply with one JSON object only:\n{"custom":[{"name":"short_name","what":"exactly how it looks, parts and colors"}],'
            '"scenes":[exactly %d of {"idea":"what the viewer must understand","bg":"place name","time":"day|night|dusk|dawn",'
            '"assets":["kind:name", 1 to 4, main subject first, kind is who|animal|thing|fx|custom],'
            '"motion":"what happens from start to end","labels":[0 to 2 very short Hindi labels],'
            '"sfx":[0 to 2 of {"at":0..1,"sound":"one of %s"}]}]}'
            % (story['title'], numbered, catalogue(index), total, '|'.join(sounds)))


MEASURE = r'''items => items.map(([kind, name]) => {const c = document.getElementById('c').getContext('2d');
 c.setTransform(1,0,0,1,0,0); c.clearRect(0,0,1080,1920);
 try { globalThis.A[kind](name, 540, 1000, 1, {}) } catch (e) { return null }
 const d = c.getImageData(0,0,1080,1920).data; let x0=1080, y0=1920, x1=0, y1=0;
 for (let j=0;j<1920;j+=4) for (let i=0;i<1080;i+=4) if (d[(j*1080+i)*4+3]>60) {x0=Math.min(x0,i);x1=Math.max(x1,i);y0=Math.min(y0,j);y1=Math.max(y1,j)}
 return x1>x0 ? [x1-x0, y1-y0, 1000-y0, y1-1000] : null})'''


def describe(assets, index, sizes, custom, lost):
    out = []
    for kind, name in assets:
        if kind == 'custom':
            out.append('(the drawing "%s" is not available: show that idea with library items and a label)' % name
                       if name in lost else 'K.%s(x,y,scale,t)  centred at x,y, about 400px at scale 1: %s' % (name, custom[name]))
        elif kind == 'fx':
            out.append("A.fx('%s',{..})  %s" % (name, index['fx'][name]))
        else:
            box = sizes.get((kind, name))
            size = ' | at scale 1 it is %dx%dpx, reaching %dpx above and %dpx below the given y' % tuple(box) if box else ''
            out.append("A.%s('%s',x,y,scale)  %s%s" % (kind, name, index[kind][name], size))
    return '\n'.join(out)


def scene_prompt(i, lines, board, listing, lib):
    s = board['scenes'][i]
    near = lambda j: board['scenes'][j]['idea'] if 0 <= j < len(lines) else 'none'
    title = ('\n- A title covers y 230..620 in this scene: put no label or face there; labels go near y=1330.'
             if i < 2 else '')
    return ('Write JavaScript for ONE scene of an animated vertical Hindi reel: only the body of function(x,H,t,p,K).\n'
            '%s\n\nCALLS FOR THIS SCENE\nA.bg(\'%s\',{time:\'%s\'})\n%s\n\nSCENE %d of %d\nNarration: %s\nViewer must '
            'understand: %s\nWhat happens: %s\nLabels: %s\nBefore it: %s\nAfter it: %s\n\n%s%s\n\nAN EXAMPLE of a good scene '
            '(another topic):\n%s\n\nAnswer as plain text: the line === SCENE %d ===, the code, the line === END ===. No code '
            'fences.' % (API % (lib.POSES, lib.FACES), s['bg'], s.get('time') or 'day', listing, i + 1, len(lines), lines[i],
                         s['idea'], s['motion'], json.dumps(s.get('labels') or [], ensure_ascii=False), near(i - 1),
                         near(i + 1), RULES, title, EXAMPLE, i + 1))


def fallback(s, custom_ok):
    """A plain but clean scene, used instead of a broken one or a copy of the neighbour."""
    code = ["const T=H.T,k=T.back(T.seg(p,.05,.45));", "A.bg('%s',{time:'%s'});" %
            (s['bg'], s.get('time') if s.get('time') in ('day', 'night', 'dusk', 'dawn') else 'day'), "A.cam('push',p,.6);"]
    spots = [(540, 1000, 2.2), (260, 1280, 1.0), (820, 1280, 1.0)]
    items = [a for a in s['assets'] if a[0] != 'fx' and (a[0] != 'custom' or a[1] in custom_ok)]
    for n, ((kind, name), (a, b, size)) in enumerate(zip(items, spots)):
        size = size if kind != 'who' else (1.7 if n == 0 else 1.0)
        b = 1290 if kind == 'who' else b
        if kind == 'custom':
            code.append('K.%s(%d,850,%.1f*k+.01,t);' % (name, a, size * .7))
        else:
            code.append("A.%s('%s',%d,%d+Math.sin(t*2+%d)*6,%.1f*k+.01);" % (kind, name, a, b, n, size))
    labels = [str(v)[:24] for v in s.get('labels') or []]
    if labels:
        code.append("A.fx('tag',{text:%s,x:540,y:1340,k:A.step(p,.3,.5)});" % json.dumps(labels[0], ensure_ascii=False))
    return '\n'.join(code)


def make(out, base, ag, cr, orm, studio, lib):
    start = time.time()
    base.UNTIL[0] = start + studio.STUDIO_TIME
    index = lib.load()[1]
    if not index.get('bg'):
        raise SystemExit('the library is missing')
    writers = Writers(base, ag, orm)
    genre = random.choice(ag.load(ag.CONFIG, {})['genres'])
    history = ag.load(ag.HISTORY, [])
    story = studio.write_story(genre, [h.get('title', '') for h in history][-30:], [h['format'] for h in history if h.get('format')][-8:])
    studio.SAVED['story'] = story
    lines, total = story['lines'], len(story['lines'])
    numbered = '\n'.join('%d. %s' % (i + 1, v) for i, v in enumerate(lines))

    sounds = list(studio.SOUNDS)
    board = writers.run({'storyboard': (board_prompt(story, numbered, total, index, sounds),
                                        check_board(total, index, studio.as_json, sounds), 32000)}).get('storyboard')
    if not board:
        raise SystemExit('no storyboard')
    scenes_board, custom = board['scenes'], board['custom']
    print('[parallel] plan: %d scenes, custom drawings: %s' % (total, ', '.join(custom) or 'none'), flush=True)

    browser = cr.Browser('2d', 'cartoon-2d')
    eyes = ThreadPoolExecutor(max_workers=1)   # Groq, alongside the writers
    try:
        def sheet(kit, code):
            return browser.page.evaluate('([k,c]) => window.__sheet(k,c)', [kit, code])

        def see(prompt, picture):
            return review.see(base, ag, prompt, picture, min(time.time() + 420, start + studio.OPENROUTER_TIME))

        def write_kit(names, notes):
            prompt = ('Write the KIT, a function body run with (x,H); x is the canvas context. Return an object with exactly these drawing '
                      'functions, each (a,b,s,t)=>{x.save();x.translate(a,b);x.scale(s,s); ...draw around 0,0...;x.restore()}, '
                      'about 400px wide at s=1, under 11000 characters in all. Flat cartoon style: dark outline #2a2233 about 6px, 2 or 3 tones, '
                      'recognisable at a glance, something moving with t.\n%s\n%s\nDraw with x and these helpers, in exactly '
                      'this argument order, none takes the canvas: H.circle(cx,cy,r,color) H.ellipse(cx,cy,rx,ry,color,rotation) '
                      'H.rect(left,top,width,height,color,cornerRadius) H.line(x1,y1,x2,y2,color,width) H.poly([[x,y],..],color). '
                      'They take no outline colour: for an outline set x.strokeStyle and call x.stroke() right after the shape.\n'
                      'No while loops, no Math.random, no comments.\nAnswer as plain text: the line '
                      '=== KIT ===, the code, the line === END ===.'
                      % ('\n'.join('%s: %s' % (n, custom[n]) for n in names), notes))

            def parse(text, tries):
                code = cr.check_code(browser)({'code': orm.sections(text).get('KIT', '')})
                have = browser.page.evaluate('c => window.__kitNames(c)', code)
                if set(names) - set(have):
                    raise ValueError('return all of: ' + ', '.join(names))
                blank = browser.page.evaluate('c => window.__blankKit(c)', code)
                if blank:
                    raise ValueError('the drawing %s paints nothing visible: check the argument order of every H call' % blank)
                return code
            return writers.run({'kit': (prompt, parse, 24000)}).get('kit')

        def judge_kit(kit, names):
            code = ("H.sky('#e8e2d4','#d9d2c4');const n=%s;n.forEach((v,i)=>{const a=n.length>1?290+(i%%2)*500:540,"
                    "b=620+Math.floor(i/2)*560;x.save();K[v](a,b,1,t);x.restore();H.text(String(i+1),a,b+270,80,'#111')});"
                    % json.dumps(names))
            verdict = see('A test sheet of numbered drawings, the same sheet at three moments. For each number: would a viewer '
                          'recognise it at a glance as the named thing?\n%s\nReply with JSON only: {"items":[{"n":1,'
                          '"score":1-10,"fix":"concrete change"}]}'
                          % '\n'.join('%d: %s' % (i + 1, custom[n]) for i, n in enumerate(names)), sheet(kit, code))
            found = {}
            for v in (verdict or {}).get('items') or []:
                try:
                    found[names[int(v['n']) - 1]] = (float(v['score']), str(v.get('fix') or ''))
                except (KeyError, IndexError, ValueError, TypeError):
                    pass
            return found

        kits, lost = {}, set()      # name -> kit source that draws it well
        todo, notes = list(custom), ''
        for attempt in range(2):
            if not todo:
                break
            code = write_kit(todo, notes)
            if not code:
                break
            try:
                verdicts = judge_kit(code, todo)
            except Exception as ex:  # noqa
                print('[parallel] kit not judged |', str(ex)[:150], flush=True)
                verdicts = {}
            print('[parallel] kit scores: %s' % {n: v[0] for n, v in verdicts.items()}, flush=True)
            for n in todo:
                if n not in verdicts or verdicts[n][0] >= 6:
                    kits[n] = code
            todo = [n for n in todo if n not in kits]
            notes = 'The last drawings were not recognisable. Fix: ' + '; '.join('%s: %s' % (n, verdicts[n][1]) for n in todo)
        lost = set(custom) - set(kits)
        parts = ''.join('try{const k=(()=>{\n%s\n})();%s}catch(e){}\n' %
                        (src, ''.join('K0.%s=k.%s;' % (n, n) for n in kits if kits[n] == src))
                        for src in dict.fromkeys(kits.values()))
        kit = 'const K0={};\n%sreturn K0;' % parts if kits else 'return {}'

        wanted = sorted({a for s in scenes_board for a in s['assets'] if a[0] in ('who', 'animal', 'thing')})
        try:
            sizes = {a: b for a, b in zip(wanted, browser.page.evaluate(MEASURE, [list(a) for a in wanted])) if b}
        except Exception as ex:  # noqa
            print('[parallel] sizes not measured |', str(ex)[:150], flush=True)
            sizes = {}
        check = cr.check_code(browser, kit)

        def task(i, extra=''):
            def parse(text, tries):
                raw = orm.sections(text).get('SCENE %d' % (i + 1), '')
                try:
                    return check({'code': raw})
                except ValueError as ex:
                    if tries and any(s in str(ex) for s in SOFT):
                        return cr.clean(raw)
                    raise
            listing = describe(scenes_board[i]['assets'], index, sizes, custom, lost)
            return (scene_prompt(i, lines, board, listing, lib) + extra, parse, 24000)

        scores, seeing = {}, {}
        limit = start + studio.OPENROUTER_TIME

        def show(i, code):
            """Renders here (the browser stays in this thread) and asks Groq in the background."""
            try:
                picture = sheet(kit, code)
                seeing[i] = picture, eyes.submit(review.look, base, ag, picture, lines[i], limit,
                                                 idea=scenes_board[i]['idea'])
            except Exception as ex:  # noqa
                print('[parallel] scene %d not rendered for review |' % (i + 1), str(ex)[:150], flush=True)

        def verdict_of(i):
            if i not in seeing:
                return None
            picture, future = seeing.pop(i)
            try:
                verdict = future.result()
            except Exception as ex:  # noqa
                print('[parallel] scene %d not reviewed |' % (i + 1), str(ex)[:150], flush=True)
                return None
            if verdict:
                q.SEEN[picture] = verdict
                print('[parallel] scene %d score %s | %s' % (i + 1, verdict[0], '; '.join(verdict[1])[:200]), flush=True)
            return verdict

        written = writers.run({i: task(i) for i in range(total)}, show)
        print('[parallel] %d of %d scenes written in %d min' % (len(written), total, (time.time() - start) / 60), flush=True)
        if len(written) * 2 < total:
            raise SystemExit('most scenes failed')
        base.UNTIL[0] = limit
        for i in sorted(written):
            verdict = verdict_of(i)
            if verdict:
                scores[i] = verdict
        left = REWRITES
        for _ in range(ROUNDS):
            missing = [i for i in range(total) if i not in written]
            poor = sorted((i for i in written if i in scores and scores[i][0] < GOOD), key=lambda i: scores[i][0])[:left]
            left -= len(poor)
            weak = missing + poor
            if not weak or time.time() - start > FIRST_TRIES:
                break
            tasks = {}
            for i in weak:
                extra = ''
                if i in scores:
                    score, fixes = scores[i]
                    extra = ('\n\nA director saw the frames of an earlier attempt and scored it %d of 10. Problems: %s.'
                             % (score, '; '.join(fixes)))
                    extra += (' Keep what works and fix these:\n%s' % written[i][:5000] if score >= 5 else
                              ' Start again with a simpler, clearer picture: fewer things, each bigger.')
                tasks[i] = task(i, extra)
            for i, code in writers.run(tasks, show).items():
                verdict = verdict_of(i)
                if i not in written or (verdict and verdict[0] >= scores.get(i, (0,))[0]):
                    written[i] = code
                    if verdict:
                        scores[i] = verdict

        final = []
        for i in range(total):
            code = written.get(i)
            if code is None or (i in scores and scores[i][0] <= 2):
                plain = fallback(scenes_board[i], set(kits))
                try:
                    code, note = check({'code': plain}), 'plain scene'
                except ValueError as ex:
                    print('[parallel] plain scene %d failed |' % (i + 1), str(ex)[:200], flush=True)
                    code, note = written.get(i) or plain, 'kept'
                if code == plain:
                    show(i, code)
                    verdict = verdict_of(i)
                    if verdict:
                        scores[i] = verdict
                print('[parallel] scene %d: %s' % (i + 1, note), flush=True)
            final.append(code)
    finally:
        base.UNTIL[0] = None
        eyes.shutdown(wait=False, cancel_futures=True)
        for close in (browser.browser.close, browser.pw.stop):
            try:
                close()
            except Exception as ex:  # noqa
                print('[parallel] browser close |', str(ex)[:100], flush=True)

    cues = []
    for i, s in enumerate(scenes_board):
        if i:
            cues.append({'line': i, 'offset': 0, 'sound': random.choice(studio.SOUNDS['whoosh']), 'volume': 0.2, 'dur': 0.8})
        for c in s['sfx']:
            try:
                offset = max(0.2, min(1.0, float(c['at'])) * len(lines[i].split()) * 0.38)
                cues.append({'line': i, 'offset': round(offset, 2), 'sound': random.choice(studio.SOUNDS[c['sound']]),
                             'volume': 0.3, 'dur': 1.8})
            except (KeyError, TypeError, ValueError):
                pass
    os.makedirs(out, exist_ok=True)
    data = {'mode': '2d', 'style': 'cartoon-2d', 'hook': story['hook'], 'lines': lines, 'kit': kit, 'scenes': final}
    files = {'index.html': cr.build(data),
             'video.json': json.dumps({'width': 1080, 'height': 1920, 'fps': 30, 'duration': 60, 'tts': {'language': 'hi-IN'}}),
             'post.json': json.dumps({'title': story['title'], 'description': story['description']}, ensure_ascii=False),
             'package.json': json.dumps({'name': 'video', 'private': True, 'dependencies': {}}),
             'audio.json': json.dumps({'auto': {'sfx': False}, 'sfx': cues}),
             'story.json': json.dumps({'title': story['title'], 'format': str(story.get('format') or '').split(':')[0]},
                                      ensure_ascii=False)}
    for name, content in files.items():
        with open(os.path.join(out, name), 'w', encoding='utf-8') as fh:
            fh.write(content)
    q.REPAIRS = 0   # the scenes were already looked at and rewritten here; the last check only reports
    print('[parallel] ready: %s | %d min' % (story['title'], (time.time() - start) / 60), flush=True)


def page(cr):
    """Called before code_reel_fixes.install, whose text placement then wraps the outline added here."""
    build = cr.build
    cr.build = lambda data: build(data).replace('\n</script></body>', '\n' + PAGE + '\n</script></body>', 1)


def install(base, ag, cr):
    studio, orm = sys.modules.get('__main__'), sys.modules.get('code_reel_openrouter')
    if not orm or not hasattr(studio, 'with_backup'):
        return
    import code_library as lib

    def report(scenes, state):
        line = lib.usage(scenes)
        print('[library] ' + line, flush=True)
        if os.environ.get('GITHUB_STEP_SUMMARY'):
            with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as fh:
                fh.write('### Library\n\n%s\n' % line)

    lib.report = report

    # Groq is kept for looking at pictures: it writes nothing
    writers = chain.writers
    chain.writers = lambda *a: [p for p in writers(*a) if p[0] != chain.GROQ]

    def no_groq(run):
        def go(*args):
            before = ag.providers
            ag.providers = lambda: [p for p in before() if not p[0].startswith('groq')]
            return run(*args)
        return go

    base.direct_2d = no_groq(base.direct_2d)
    cr.generate = no_groq(cr.generate)
    older = orm.make

    def new(out):
        if os.environ.get('STYLE', '').strip() not in ('', 'auto', 'cartoon-2d'):
            return older(out)
        try:
            return make(out, base, ag, cr, orm, studio, lib)   # already inside studio.polished
        except (SystemExit, Exception) as ex:  # noqa
            print('::warning::parallel path failed, trying the step-by-step path | %s' % str(ex)[:300], flush=True)
            base.UNTIL[0] = None
            return older(out)

    orm.make = new
