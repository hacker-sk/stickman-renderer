"""Fixes for what went wrong in the first scheduled code reels, installed last by code_reel_probe.py.
1. Page: dark blocks painted over the lower part of the picture are skipped, and text is kept inside the frame.
2. Scene checks: a missing helper name is repaired when the kit has it, and the model is told the real error.
3. Page: a canvas passed as the first argument of an H helper is ignored, so the drawing still appears.
4. Kit checks: every (a,b,s,t) drawing is drawn once, so one that crashes is never accepted.
5. Page: a colour where H.ellipse expects its rotation is drawn as the outline instead of erasing the shape."""
import re
import sys

# runs inside the reel page, before polish.js
PAGE = r'''// code_reel_fixes.py
{const rect=H.rect,sky=H.sky,fill=x.fillText.bind(x),A=H.A;let backed=false,inBg=false;
H.sky=(...a)=>{if(!inBg)backed=false;return sky(...a)};
if(A&&A.bg){const bg=A.bg;A.bg=(...a)=>{const was=inBg;inBg=true;try{return bg(...a)}finally{inBg=was;backed=true}}}
const dark=c=>{if(typeof c!=='string')return false;let v,m;
 if((m=c.match(/^#([0-9a-f]{3,8})$/i))){let h=m[1];if(h.length<6)h=[...h].map(d=>d+d).join('');v=[0,2,4,6].map(i=>i<h.length?parseInt(h.substr(i,2),16):255);v[3]/=255}
 else if((m=c.match(/^rgba?\(([^)]+)\)/))){v=m[1].split(',').map(Number);if(v.length<4)v[3]=1}else return false;
 return v[3]>=.5&&.299*v[0]+.587*v[1]+.114*v[2]<80};
H.rect=(a,b,w,h,c,r)=>{if(!inBg&&w>=900&&(b>=1350&&h>=40||backed&&b>=1150&&h>=300)&&dark(c))return;return rect(a,b,w,h,c,r)};
x.fillText=(s,a,b,w)=>{const m=x.getTransform(),at=m.transformPoint(new DOMPoint(a,b));let wide=x.measureText(s).width;
 if(w!==undefined)wide=Math.min(wide,w);wide*=Math.hypot(m.a,m.b);
 const left=x.textAlign==='center'?at.x-wide/2:x.textAlign==='right'||x.textAlign==='end'?at.x-wide:at.x;
 const dx=wide>1032?0:left<24?24-left:left+wide>1056?1056-wide-left:0;
 x.save();x.setTransform(m.a,m.b,m.c,m.d,m.e+dx,m.f);fill(s,a,b,w);x.restore()};}
// models often end H.ellipse with an outline colour; as a rotation that painted nothing
{const ellipse=H.ellipse;H.ellipse=(a,b,rx,ry,c,rot,...more)=>{if(typeof rot!=='string')return ellipse(a,b,rx,ry,c,rot,...more);
 ellipse(a,b,rx,ry,c);x.save();x.strokeStyle=rot;x.lineWidth=Math.min(x.lineWidth,8);x.stroke();x.restore()}}
// models often write H.circle(x, ...): drop the canvas; H.circle(x, r) and H.ellipse(x, rx, ry) mean "around 0,0"
for(const n of ['circle','rect','line','poly','ellipse','text','glow','sky']){const f=H[n];if(!f)continue;
 H[n]=(...a)=>{if(a[0]===x){a.shift();const num=a.filter(v=>typeof v==='number').length;
   if(n==='circle'&&num===1||n==='ellipse'&&num===2)a.unshift(0,0)}return f.apply(H,a)}}
window.__drawKit=code=>{const strict=window.__strict;window.__strict=false;
 try{for(const [n,f] of Object.entries(makeKit(code)||{}))if(typeof f==='function'&&f.length===4){x.save();
   try{f(540,960,1,1)}catch(e){return 'the drawing '+n+' crashes: '+e.message}finally{x.restore()}}
  return ''}catch(e){return String(e)}finally{window.__strict=strict;x.reset()}};'''

MARK = '\n</script></body>'
MISSING = re.compile(r'ReferenceError: (\w+) is not defined')
ALIAS = {'T': 'H.T', 'A': 'H.A'}
FAILS = []   # why the scenes of the current answer were refused


def helper_names(browser, kit):
    try:
        return browser.page.evaluate('c=>window.__kitNames(c)', kit) or []
    except Exception:  # noqa
        return []


def crash(browser, code):
    try:
        return browser.page.evaluate('c=>window.__drawKit?window.__drawKit(c):""', code)
    except Exception:  # noqa
        return ''


def checked(plain):
    def check_code(browser, kit=None):
        run = plain(browser, kit)

        def check(d):
            added = []
            while True:
                try:
                    code = run(d)
                    break
                except ValueError as ex:
                    found = MISSING.search(str(ex))
                    name = found.group(1) if found else None
                    names = helper_names(browser, kit) if name and kit is not None else []
                    source = ALIAS.get(name) or ('K.' + name if name in names else None)
                    # a set and an action joined by the backup path cannot take a new first line
                    if kit is not None and source and name not in added and not str(d.get('code')).startswith('{\n'):
                        added.append(name)
                        d = dict(d, code='const %s=%s;\n%s' % (name, source, d.get('code')))
                        continue
                    text = str(ex)
                    if name and kit is not None:
                        text += '. The only shared helpers are: %s. Call them as K.name, or draw it inside the scene' % (
                            ', '.join('K.' + n for n in names) or 'none')
                    FAILS.append(text)
                    raise ValueError(text)
            broken = crash(browser, code) if kit is None else ''
            if broken:
                FAILS.append(broken)
                raise ValueError(broken)
            return code
        return check
    return check_code


def told(ask):
    """'every scene failed to run' alone teaches the model nothing: send the reasons with it."""
    def go(what, prompt, parse, size, think=True, models=None, images=(), tries=6):
        def explain(text):
            del FAILS[:]
            try:
                return parse(text)
            except ValueError as ex:
                if FAILS and 'every scene failed' in str(ex):
                    raise ValueError('every scene failed to run: ' + '; '.join(list(dict.fromkeys(FAILS))[:2]))
                raise
        return ask(what, prompt, explain, size, think, models, images, tries)
    return go


def install(cr):
    build = cr.build
    cr.build = lambda data: build(data).replace(MARK, '\n' + PAGE + MARK, 1)
    cr.check_code = checked(cr.check_code)
    studio = sys.modules.get('__main__')
    if hasattr(studio, 'with_backup'):
        studio.ask = told(studio.ask)
