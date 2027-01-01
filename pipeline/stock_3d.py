"""Free 3D models (Poly Haven; Poly Pizza when POLY_PIZZA_KEY is set), rendered to a turning clip with a clear
background so it can sit on top of footage."""
import base64
import mimetypes
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import quote, unquote

import requests

from pipeline import stock_web as web
from pipeline.stock_providers import UA, cand, env, get

CREDIT = 'Powered by Poly Haven (CC0)'
_catalogue = {}

PAGE = """<!doctype html><body style="margin:0;background:transparent"><script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.165.0/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.165.0/examples/jsm/"}}</script><script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const renderer = new THREE.WebGLRenderer({alpha: true, antialias: true, preserveDrawingBuffer: true});
renderer.setSize(720, 720); document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 1, 0.01, 1000);
scene.add(new THREE.HemisphereLight(0xffffff, 0x555566, 2.4));
const sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.position.set(3, 5, 4); scene.add(sun);
new GLTFLoader().load('MODEL', g => {
  const box = new THREE.Box3().setFromObject(g.scene), centre = box.getCenter(new THREE.Vector3());
  const radius = box.getSize(new THREE.Vector3()).length() / 2;
  const pivot = new THREE.Group(); g.scene.position.sub(centre); pivot.add(g.scene); scene.add(pivot);
  const far = radius / Math.sin(15 * Math.PI / 180);
  camera.position.set(0, far * 0.34, far * 0.94); camera.lookAt(0, 0, 0);
  window.frame = a => { pivot.rotation.y = a; renderer.render(scene, camera); return renderer.domElement.toDataURL('image/png'); };
}, undefined, e => { window.failed = String(e); });
</script></body>"""


def poly_haven(q):
    if not _catalogue:
        _catalogue.update(get('https://api.polyhaven.com/assets', {'t': 'models'}))
    words = [w.rstrip('s') for w in q.lower().split() if len(w) > 2]
    scored = []
    for ident, a in _catalogue.items():
        text = ' '.join([a.get('name', '')] + a.get('tags', []) + a.get('categories', [])).lower()
        hits = sum(w in text for w in words)
        if hits:
            scored.append((hits, a.get('download_count', 0), ident))
    for _, _, ident in sorted(scored, reverse=True)[:3]:
        thumb = 'https://cdn.polyhaven.com/asset_img/thumbs/' + ident + '.png?width=448'
        yield cand('polyhaven', 'model', ident, thumb, CREDIT, 'https://polyhaven.com/a/' + ident)


def poly_pizza(q):
    d = get('https://api.poly.pizza/v1.1/search/' + quote(q), {'Limit': 4}, {'x-auth-token': env('POLY_PIZZA_KEY')})
    for m in d.get('results', [])[:3]:
        if m.get('Download'):
            who = (m.get('Creator') or {}).get('Username', '')
            yield cand('poly_pizza', 'model', m['Download'], m.get('Thumbnail'), who + ' (' + str(m.get('Licence', '')) + ')')


def search(q):
    out = []
    for fn in ([poly_pizza] if env('POLY_PIZZA_KEY') else []) + [poly_haven]:
        try:
            out += list(fn(q))
        except Exception as e:  # noqa
            web.warn('3D ' + fn.__name__ + ': ' + str(e)[:120])
    return out


def save(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(url, headers=UA, timeout=120)
    r.raise_for_status()
    path.write_bytes(r.content)


def fetch(c):
    """Download a model with its textures. Returns (folder, main file name)."""
    folder = Path(tempfile.mkdtemp(prefix='model_'))
    if c['provider'] == 'polyhaven':
        main = get('https://api.polyhaven.com/files/' + c['url'])['gltf']['1k']['gltf']
        save(main['url'], folder / 'model.gltf')
        for rel, item in (main.get('include') or {}).items():
            target = (folder / rel).resolve()
            if folder.resolve() in target.parents:  # names come from outside: stay inside the folder
                save(item['url'], target)
        return folder, 'model.gltf'
    save(c['url'], folder / 'model.glb')
    return folder, 'model.glb'


def render(c, out, seconds=4, fps=30):
    """A full turn of the model as a .mov with transparency."""
    folder, name = fetch(c)
    frames = Path(tempfile.mkdtemp(prefix='frames_'))

    def serve(route):
        rel = unquote(route.request.url.split('model.local/', 1)[1])
        if rel == '':
            return route.fulfill(content_type='text/html', body=PAGE.replace('MODEL', name))
        target = (folder / rel).resolve()
        if folder.resolve() in target.parents and target.is_file():
            return route.fulfill(content_type=mimetypes.guess_type(rel)[0] or 'application/octet-stream',
                                 body=target.read_bytes())
        return route.fulfill(status=404, body='')

    p = web.browser().new_page(viewport={'width': 720, 'height': 720})
    try:
        p.route('https://model.local/**', serve)
        p.goto('https://model.local/')
        p.wait_for_function('window.frame || window.failed', timeout=90000)
        if p.evaluate('window.failed || ""'):
            raise RuntimeError('model did not load: ' + p.evaluate('window.failed')[:120])
        total = int(seconds * fps)
        for i in range(total):
            data = p.evaluate('a => window.frame(a)', 6.283185 * i / total)
            (frames / ('%04d.png' % i)).write_bytes(base64.b64decode(data.split(',', 1)[1]))
    finally:
        p.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', str(frames / '%04d.png'),
                    '-c:v', 'png', str(out)], check=True, timeout=600)
    return out
