"""Generated pictures for a Stock Video package. Any scene, cut or picture layer may carry "gen" (see jobs/stock_images.md).
  plan PKG      which pictures Flow Cloud has to make (stdlib only)
  flowenv PKG   Flow Cloud settings of the package -> GITHUB_ENV
  run PKG       collect / make the pictures, give them to the package as "url", then render the video
Makers: flow_cloud (default) and cloudflare for anything Flow missed; paid Gemini only when the package asks."""
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PROMPTS = ROOT / 'flow-batch/prompts/shorts_flow.json'
MAKERS = {'flow': 'flow_cloud', 'flowcloud': 'flow_cloud', 'cloudflare': 'cloudflare', 'cf': 'cloudflare',
          'gemini': 'gemini_paid', 'geminipaid': 'gemini_paid', 'paidgemini': 'gemini_paid'}


def maker_of(value, default='flow_cloud'):
    key = re.sub(r'[^a-z]', '', str(value or '').lower())
    if key and key not in MAKERS:
        print('::warning::picture maker "%s" is not understood, using %s' % (value, default))
    return MAKERS.get(key, default)


def vertical(pkg):
    return str(pkg.get('format')).lower() in ('vertical', 'portrait', '9:16', 'short')


def requests_of(pkg):
    """(nodes, jobs): every dict in the scenes with "gen", and the different (maker, prompt) pictures to make."""
    nodes = []
    style = ' '.join(str(pkg.get('image_style') or '').split())

    def walk(x, layer):
        if isinstance(x, list):
            for v in x:
                walk(v, layer)
        elif isinstance(x, dict):
            if x.get('gen'):
                g = x['gen'] if isinstance(x['gen'], dict) else {'prompt': x['gen']}
                text = ' '.join(str(g.get('prompt') or '').split())
                if text and style and g.get('style') is not False:
                    text = text.rstrip('. ') + '. ' + style
                nodes.append((x, layer, (maker_of(g.get('maker'), maker_of(pkg.get('image_mode'))), text)))
            for k, v in x.items():
                if k != 'gen':
                    walk(v, k == 'layers')

    walk(pkg.get('scenes'), False)
    return nodes, list(dict.fromkeys(job for _, _, job in nodes if job[1]))


def write_env(name, values):
    with open(os.environ.get(name) or os.devnull, 'a', encoding='utf-8') as fh:
        for k, v in values.items():
            fh.write('%s=%s\n' % (k, ' '.join(str(v).split())))


def plan(pkg):
    jobs = requests_of(pkg)[1]
    prompts = ['[s%02d] %s' % (i + 1, t[:3500]) for i, t in enumerate(t for m, t in jobs if m == 'flow_cloud')]
    if prompts:
        PROMPTS.parent.mkdir(parents=True, exist_ok=True)
        PROMPTS.write_text(json.dumps(prompts, ensure_ascii=False, indent=1), encoding='utf-8')
    print('pictures asked for: %d, of them Flow Cloud: %d' % (len(jobs), len(prompts)))
    write_env('GITHUB_OUTPUT', {'flow': 'true' if prompts else 'false', 'aspect': '9:16' if vertical(pkg) else '16:9'})


def flowenv(pkg):
    fc = pkg.get('flow_cloud') if isinstance(pkg.get('flow_cloud'), dict) else {}

    def pick(key, default):
        return default if fc.get(key) in (None, '') else fc[key]

    def num(key, default, low, high):
        try:
            return int(min(high, max(low, float(pick(key, default)))))
        except (TypeError, ValueError):
            return default

    browser = 'chromium' if str(fc.get('browser')).lower().startswith(('chrom', 'playwright')) else 'camoufox'
    values = {'FLOW_BROWSER': browser, 'FLOW_NO_EXT': '1' if browser == 'camoufox' else '',
              'FLOW_NET': 'direct' if str(fc.get('network') or '').lower() in ('direct', 'vm', 'github', 'none', 'off') else 'phone',
              'FLOW_MODEL': pick('model', os.environ.get('VAR_FLOW_MODEL') or 'Nano Banana 2.1'),
              'FLOW_ASPECT': pick('aspect', '9:16' if vertical(pkg) else '16:9'), 'FLOW_TYPE_MODE': pick('type_mode', 'type'),
              'FLOW_DELAY_MIN': num('delay_min', 45, 0, 300), 'FLOW_DELAY_MAX': num('delay_max', 90, 0, 300),
              'SHORTS_CHUNK': num('batch', 5, 1, 10), 'SHORTS_PAUSE_MIN': num('pause_min', 2, 0, 10),
              'SHORTS_PAUSE_MAX': num('pause_max', 6, 0, 10)}
    print('Flow Cloud settings:', values)
    write_env('GITHUB_ENV', values)


def numbered(folder, count):
    """{position: file} for the scene_NN pictures that Flow Cloud and the Gemini grid write."""
    found = {}
    for p in sorted(Path(folder).rglob('*')):
        m = re.match(r'scene_(\d+)\.(png|jpe?g|webp)$', p.name, re.I)
        if m and 0 < int(m.group(1)) <= count:
            found[int(m.group(1)) - 1] = p.resolve()
    return found


def gemini_pictures(texts, pkg, out):
    work = out / 'gemini'
    work.mkdir(parents=True, exist_ok=True)
    cfg = {k: v for k, v in pkg.items() if k.startswith('gemini_')}
    cfg.update(gemini_mode='now', gemini_ratio='9:16' if vertical(pkg) else '16:9')
    (work / 'package.json').write_text(json.dumps(cfg), encoding='utf-8')
    (work / 'prompts.json').write_text(json.dumps(texts, ensure_ascii=False), encoding='utf-8')
    try:
        subprocess.run([sys.executable, str(ROOT / 'pipeline/gemini_grid.py'), 'run', '--package', str(work / 'package.json'),
                        '--prompts', str(work / 'prompts.json'), '--prep', str(work), '--origin', 'standalone',
                        '--out', str(work)], timeout=1800)
    except Exception as e:  # noqa
        print('::warning::paid Gemini pictures stopped: ' + str(e)[:200])
    return numbered(work / 'images', len(texts))


def cloudflare_pictures(jobs, pkg, out, sv):
    import render_hindi as rh
    from pipeline import image_fields as IF
    draw = IF.cloudflare_provider(rh)
    before = (getattr(rh, 'GEN_W', None), getattr(rh, 'GEN_H', None))
    rh.GEN_W, rh.GEN_H = (768, 1344) if vertical(pkg) else (1344, 768)

    def one(item):
        i, job = item
        for attempt in range(3):
            try:
                path = out / ('cf_%03d.png' % i)
                draw(job[1]).convert('RGB').save(path)
                return job, path.resolve()
            except Exception as e:  # noqa
                error = e
                if 'busy' not in str(e):
                    break
                time.sleep(5)
        sv.note('cloudflare picture', error)
        return job, None

    with ThreadPoolExecutor(4) as pool:
        made = {job: path for job, path in pool.map(one, enumerate(jobs)) if path}
    rh.GEN_W, rh.GEN_H = before
    return made


def make_pictures(pkg, sv):
    nodes, jobs = requests_of(pkg)
    out = ROOT / 'gen_images'
    out.mkdir(exist_ok=True)
    flow = [j for j in jobs if j[0] == 'flow_cloud']
    made = {flow[i]: p for i, p in numbered(ROOT / 'flow_in', len(flow)).items()}
    from_flow = len(made)
    paid = [j for j in jobs if j[0] == 'gemini_paid']
    if paid:
        made.update({paid[i]: p for i, p in gemini_pictures([t for _, t in paid], pkg, out).items()})
    from_paid = len(made) - from_flow
    rest = [j for j in jobs if j not in made]
    if rest:
        made.update(cloudflare_pictures(rest, pkg, out, sv))
    print('pictures: %d of %d made (Flow Cloud %d, paid Gemini %d, Cloudflare %d)' % (
        len(made), len(jobs), from_flow, from_paid, len(made) - from_flow - from_paid))
    for node, layer, job in nodes:
        node.pop('gen')
        if layer:
            node.setdefault('kind', 'image')
        if job in made:
            node['url'] = str(made[job])
        else:
            node.setdefault('search', job[1][:80])
            sv.note('picture not made, searched instead', job[1][:80])
    return {str(p) for p in made.values()}


def hold(sync, pictures):
    """A generated picture stays as long as the package gives it: nothing is searched or drawn to fill in for it."""
    length_of, clips_for, stand_in = sync.length_of, sync.clips_for, sync.stand_in

    def whole_cut(entry, spare, taken, need):
        pick = (entry.get('picks') or [{}])[0]
        path = sync.download(pick) if pick.get('url') in pictures else None
        if not path:
            return clips_for(entry, spare, taken, need)
        sync.SEEN[0].add(pick['url'])
        return [(path, need, True, pick.get('focus') or (.5, .5), pick['kind'])], 0.0

    sync.length_of = lambda path: (999.0, True) if str(path) in pictures else length_of(path)
    sync.clips_for = whole_cut
    sync.stand_in = lambda cfg, *a: {} if str(cfg.get('url')) in pictures else stand_in(cfg, *a)


def run(path):
    from pipeline import stock_last  # installs every layer of the engine
    sv = stock_last.sv
    try:
        pkg = json.loads(Path(path).read_text(encoding='utf-8'))
        if requests_of(pkg)[0]:
            hold(stock_last.sync, make_pictures(pkg, sv))
            Path(path).write_text(json.dumps(pkg, ensure_ascii=False), encoding='utf-8')
    except Exception as e:  # noqa
        sv.note('generated pictures', e)
    sys.argv = [sys.argv[0], path]
    sv.main()


if __name__ == '__main__':
    command, package = sys.argv[1], sys.argv[2]
    if command == 'run':
        run(package)
    else:
        try:
            data = json.loads(Path(package).read_text(encoding='utf-8'))
        except Exception as e:  # noqa
            print('::warning::package is not valid JSON: ' + str(e)[:150])
            data = {}
        {'plan': plan, 'flowenv': flowenv}[command](data)
