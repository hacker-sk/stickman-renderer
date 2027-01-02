"""Camera moves, looks, sudden effects, layers (meme, green screen, screen blend) and built-in sounds. All FFmpeg."""
import json
import subprocess

W, H, FPS = 1080, 1920, 30
BW, BH = 1620, 2880  # working size, so zooms stay sharp
ENC = ['-an', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
       '-video_track_timescale', '15360']

MOVES = ['static', 'slow_in', 'slow_out', 'dolly', 'pan_left', 'pan_right', 'pulse', 'punch_in', 'snap_zoom', 'crash_zoom',
         'focus', 'shake']
SEPIA = 'colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131'
LOOKS = {
    'bw': 'hue=s=0', 'sepia': SEPIA, 'warm': 'colorbalance=rs=.08:bs=-.07', 'cold': 'colorbalance=rs=-.08:bs=.1',
    'red': 'colorbalance=rs=.22:gs=-.06:bs=-.06', 'vivid': 'eq=saturation=1.3:contrast=1.06',
    'dark': 'eq=brightness=-0.06:contrast=1.12:saturation=0.8', 'vignette': 'vignette=PI/4',
    'grain': 'noise=alls=14:allf=t+u', 'mirror': 'hflip',
    'old_film': SEPIA + ",noise=alls=20:allf=t+u,vignette=PI/4,eq=brightness='0.04*sin(t*23)':eval=frame",
    'vhs': 'rgbashift=rh=5:bh=-5,noise=alls=10:allf=t,eq=saturation=1.25',
    'glitch': "rgbashift=rh=22:bh=-22:enable='lt(mod(t,0.6),0.14)',noise=alls=40:allf=t:enable='lt(mod(t,0.6),0.14)'",
    'letterbox': 'drawbox=x=0:y=0:w=iw:h=190:color=black:t=fill,drawbox=x=0:y=ih-190:w=iw:h=190:color=black:t=fill',
    # sudden effects: {t} is the moment of the trigger word
    'flash': "eq=brightness='if(between(t,{t},{t}+0.22),0.8*(1-(t-{t})/0.22),0)':eval=frame",
    'bw_hit': "hue=s=0:enable='gte(t,{t})'", 'red_hit': "colorbalance=rs=.45:gs=-.2:bs=-.2:enable='between(t,{t},{t}+0.5)'",
    'invert': "negate=enable='between(t,{t},{t}+0.12)'", 'blur_hit': "gblur=sigma=20:enable='between(t,{t},{t}+0.3)'",
}
TRANSITIONS = {'cut': '', 'flash': LOOKS['flash'].replace('{t}', '0'), 'fade': 'fade=t=in:d=0.3',
               'whip': "dblur=angle=0:radius=60:enable='lt(t,0.16)'", 'blur': "gblur=sigma=22:enable='lt(t,0.2)'",
               'glitch': "rgbashift=rh=30:bh=-30:enable='lt(t,0.2)'", 'zoom': '',
               'static': "drawbox=c=gray:t=fill:enable='lt(t,0.2)',noise=alls=100:allf=t+u:enable='lt(t,0.2)'"}
SOUNDS = {
    'static': 'anoisesrc=d=0.22:a=0.3',
    'pop': 'sine=f=620:d=0.09,afade=t=out:st=0.02:d=0.07',
    'ding': 'sine=f=1320:d=0.6,afade=t=out:st=0.05:d=0.55',
    'boom': 'sine=f=55:d=0.8,afade=t=out:st=0.1:d=0.7,volume=4',
    'whoosh': 'anoisesrc=d=0.45:c=pink:a=0.7,bandpass=f=900:w=700,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.2,volume=3',
    'riser': 'aevalsrc=0.35*sin(2*PI*(180+320*t)*t):d=1.4,afade=t=in:d=1.2',
    'glitch': 'anoisesrc=d=0.25:a=0.4,tremolo=f=30:d=0.9',
    'scratch': 'aevalsrc=0.4*sin(2*PI*(900-1500*t)*t+8*sin(60*t)):d=0.4',
    'heartbeat': "sine=f=60:d=1.5,volume='if(lt(mod(t,0.6),0.13),4,0)':eval=frame",
}
POS = {'center': (.5, .45), 'top': (.5, .22), 'bottom': (.5, .63), 'tl': (.27, .2), 'tr': (.73, .2), 'bl': (.27, .63),
       'br': (.73, .63), 'full': (.5, .5)}


def ff(*args):
    p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + [str(a) for a in args], capture_output=True, text=True, timeout=600)
    if p.returncode != 0:
        raise RuntimeError('ffmpeg: ' + p.stderr.strip()[-300:])


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height:format=duration,format_name', '-of',
                          'json', str(path)], capture_output=True, text=True, check=True, timeout=60).stdout
    d = json.loads(out)
    v = next((s for s in d.get('streams', []) if s.get('width')), {})
    f = d.get('format', {})
    try:
        dur = float(f.get('duration') or 0)
    except ValueError:
        dur = 0.0
    return v.get('width', 0), v.get('height', 0), dur, f.get('format_name', '')


def is_still(fmt):
    return 'image2' in fmt or fmt.endswith('_pipe') and 'gif' not in fmt


def camera(move, n, k, fx, fy, entry_zoom):
    z = {'static': '1', 'slow_in': f'1+0.12*on/{n}', 'slow_out': f'1.14-0.12*on/{n}', 'dolly': f'1+0.3*on/{n}',
         'pan_left': '1.18', 'pan_right': '1.18', 'pulse': '1.03+0.05*abs(sin(on*PI/15))',
         'punch_in': f'if(lt(on,{k}),1.02,min(1.45,1.25+0.05*(on-{k})))',
         'snap_zoom': f'if(between(on,{k},{k}+22),1.5,1.03)', 'crash_zoom': f'1+0.8*min(1,pow(max(0,on-{k})/9,2))',
         'focus': f'1.02+0.75*min(1,max(0,(on-{k})/12))', 'shake': '1.14'}.get(move, f'1+0.12*on/{n}')
    if entry_zoom:
        z = f'({z})*if(lt(on,8),1+0.045*(8-on),1)'
    x, y = f'{fx}*iw-iw/zoom/2', f'{fy}*ih-ih/zoom/2'
    if move == 'pan_left':
        x = f'(iw-iw/zoom)*(1-on/{n})'
    if move == 'pan_right':
        x = f'(iw-iw/zoom)*on/{n}'
    if move == 'shake':
        x += f'+if(between(on,{k},{k}+20),45*sin(on*2.9),0)'
        y += f'+if(between(on,{k},{k}+20),35*cos(on*3.7),0)'
    return f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS}"


def odd_shape(w, h):
    return bool(w and h) and not 0.72 < (w / h) / (W / H) < 1.4


def fitted():
    return (f'split[a][b];[a]scale={BW}:{BH}:force_original_aspect_ratio=increase,crop={BW}:{BH},boxblur=30:2[bg];'
            f'[b]scale={BW}:{BH}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2')


def shot(src, kind, frames, out, move='slow_in', focus=(.5, .5), hit=0.3, looks=(), transition='cut'):
    """One base shot. src None = dark background."""
    fx, fy = focus
    k = max(0, min(frames - 1, int(hit * FPS)))
    chain, pre = [], []
    if src is None:
        inp = ['-f', 'lavfi', '-i', f'color=c=0x101418:s={BW}x{BH}:r={FPS}']
    else:
        w, h, dur, fmt = probe(src)
        if is_still(fmt):
            canvas = str(out) + '.png'
            if odd_shape(w, h):
                vf = fitted()
            else:
                vf = f'scale={BW}:{BH}:force_original_aspect_ratio=increase,crop={BW}:{BH}'
            ff('-i', src, '-vf', vf, '-frames:v', 1, canvas)
            inp = ['-loop', 1, '-framerate', FPS, '-i', canvas]
        else:
            need = frames / FPS
            if 'gif' in fmt:
                inp = ['-ignore_loop', 0, '-i', src]
            elif dur > need * 3 + 4:
                inp = ['-ss', round(dur * 0.25, 2), '-i', src]  # skip intros and title cards of long films
            else:
                inp = ['-stream_loop', -1, '-i', src]
            if 'slowmo' in looks:
                pre.append('setpts=1.8*PTS')
            if odd_shape(w, h):
                pre += [f'fps={FPS}', fitted()]
                fx = fy = 0.5
            else:
                pre += [f'fps={FPS}', f'scale={BW}:{BH}:force_original_aspect_ratio=increase',
                        f"crop={BW}:{BH}:x='(iw-{BW})*{fx}':y='(ih-{BH})*{fy}'"]
    chain += pre + ['setsar=1', camera(move, frames, k, fx, fy, transition == 'zoom')]
    if 'freeze' in looks and k > 0:
        chain.append(f'trim=end_frame={k + 1},tpad=stop_mode=clone:stop={frames - k}')
    t = round(k / FPS, 3)
    chain += [LOOKS[n].replace('{t}', str(t)) for n in looks if n in LOOKS]
    if TRANSITIONS.get(transition):
        chain.append(TRANSITIONS[transition])
    ff(*inp, '-vf', ','.join(chain), '-frames:v', frames, *ENC, out)


def blank(frames, out):
    """A plain background, for a shot that cannot be rendered any other way."""
    ff('-f', 'lavfi', '-i', f'color=c=0x101418:s={W}x{H}:r={FPS}', '-frames:v', frames, *ENC, out)


def corner_colour(path):
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', '0.5', '-i', str(path), '-frames:v', '1', '-vf',
                        'crop=16:16:4:4,scale=1:1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, timeout=60)
    return tuple(p.stdout[:3]) if len(p.stdout) >= 3 else (128, 128, 128)


def composite(base, layers, out, frames):
    """layers: dicts with path, mode (pip|key|screen), t0, t1, pos, size, anim."""
    args, graph, last = ['-i', base], [], '0:v'
    for i, l in enumerate(layers, 1):
        _, _, _, fmt = probe(l['path'])
        if is_still(fmt):
            png = str(l['path']) + '.still.png'  # only a real image file can be looped
            ff('-i', l['path'], '-frames:v', 1, png)
            args += ['-loop', 1, '-framerate', FPS, '-i', png]
        elif 'gif' in fmt:
            args += ['-ignore_loop', 0, '-i', l['path']]
        else:
            args += ['-stream_loop', -1, '-i', l['path']]
        t0, t1 = round(l['t0'], 3), round(l['t1'], 3)
        on = f"enable='between(t,{t0},{t1})'"
        cover = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}'
        if l['mode'] == 'screen':
            graph.append(f'[{last}]format=gbrp[b{i}];[{i}:v]fps={FPS},{cover},setsar=1,format=gbrp[l{i}];'
                         f'[b{i}][l{i}]blend=all_mode=screen:{on}[v{i}]')
        else:
            cx, cy = POS.get(l.get('pos'), POS['top'])
            width = int(W * float(l.get('size') or 0.55)) // 2 * 2
            anim = l.get('anim') or 'pop'
            head = f'[{i}:v]fps={FPS},setpts=PTS-STARTPTS+{t0}/TB,'
            if l['mode'] == 'key':
                r, g, b = l['key']
                size = cover if l.get('pos', 'full') == 'full' else f'scale={width}:-2'
                head += f'{size},chromakey=0x{r:02x}{g:02x}{b:02x}:0.16:0.08,despill=type=green'
                if l.get('pos', 'full') == 'full':
                    cx, cy, anim = .5, .5, 'none'
            elif anim == 'pop':
                head += f"format=rgba,scale=w='2*trunc({width}*min(1,0.5+4*max(0,t-{t0}))/2)':h=-2:eval=frame"
            else:
                head += f'format=rgba,scale={width}:-2'
            x, y = f'W*{cx}-w/2', f'H*{cy}-h/2'
            if anim == 'slide':
                x += f'-4500*max(0,{t0}+0.25-t)'
            if anim == 'shake':
                x += '+14*sin(t*41)'
            if anim == 'float':
                y += '+28*sin(t*3)'
            graph.append(f"{head}[l{i}];[{last}][l{i}]overlay=x='{x}':y='{y}':{on}:eof_action=pass[v{i}]")
        last = f'v{i}'
    graph.append(f'[{last}]format=yuv420p[out]')
    ff(*args, '-filter_complex', ';'.join(graph), '-map', '[out]', '-frames:v', frames, *ENC, out)


def sound(name, out):
    ff('-f', 'lavfi', '-i', SOUNDS[name], '-ar', 44100, '-ac', 1, out)


def mix_sounds(voice, items, out):
    """items: (path, start seconds, volume). Returns the voice track with the sounds added."""
    if not items:
        return voice
    args, chains, labels = ['-i', voice], [], ''
    for i, (path, at, vol) in enumerate(items, 1):
        args += ['-t', 6, '-i', path]
        chains.append(f'[{i}:a]aresample=44100,volume={vol},adelay={int(at * 1000)}:all=1[s{i}]')
        labels += f'[s{i}]'
    chains.append(f'[0:a]aresample=44100,apad=pad_dur=1[v];[v]{labels}amix=inputs={len(items) + 1}:duration=first:normalize=0[a]')
    ff(*args, '-filter_complex', ';'.join(chains), '-map', '[a]', out)
    return out
