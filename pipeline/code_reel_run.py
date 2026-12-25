#!/usr/bin/env python3
"""Entry point of the code reels workflow: code_reel.py plus the quality contract, tolerant reading of model answers and
Nemotron first on NVIDIA. The other workflows are not touched.

  python pipeline/code_reel_run.py --out DIR
"""
import json
import os
import re
import sys

FENCE = re.compile(r'```[a-zA-Z]*[ \t]*\n(.*?)```', re.S)

API_3D = '''Three.js 0.160 is given as THREE (no imports, loaders, texture files or TextGeometry).
The page already has the camera (it frames your subject and orbits), lights, shadows, background and dust: never make your own.
Return {subject, background:[topColor,bottomColor], update(t,p)}. subject is ONE THREE.Group holding the focal object, compact and
about equally wide and tall (roughly 6 units). No ground, floor, island, wall or far away objects.
Helpers: G.mat(color,{metal,rough,glow}) material; G.gear(radius,teeth,depth,color) a detailed toothed wheel facing +z, turn it with
gear.rotation.z (meshing gears turn opposite ways, speed inverse to teeth).
Build rich detail from 20 or more meshes (bevels, rings, rods, rivets, pointers, layers). At least 5 parts move on their own in
update(t,p): spinning, orbiting, assembling from apart, opening, pulsing. Set positions from t and p only (no accumulating).
Use RND() for random numbers.'''

QUALITY_2D = '''
Also available: H.gear(x,y,radius,teeth,angle,color) and H.glow(x,y,radius,color).
Draw rich layered pictures: detailed background, middle and large foreground focal object, shading and highlights. At least 5
things move with t and p (parts assemble, turn, travel, grow), with easing, never only one small object.'''

BRAINSTORM = '''\nFor every line, first think of three different visual ideas and keep the clearest and most surprising one. Each
scene description names one large focal object that shows exactly what the line says, at least 4 moving parts and what they do
over time. Neighbouring scenes must look clearly different (object, action, colors). One or two sentences per scene.'''


def tidy(text):
    """The model's answer as one clean JSON object, or a ValueError that is sent back to the model."""
    text = text.split('</think>')[-1].strip()
    if not text:
        raise ValueError('the answer was empty; think briefly and reply with the JSON object')
    reader = json.JSONDecoder(strict=False)   # allows real line breaks inside code strings
    best, size = None, 0
    pos = text.find('{')
    while pos >= 0:
        try:
            data, end = reader.raw_decode(text, pos)
            if isinstance(data, dict) and end - pos > size:
                best, size = data, end - pos
            pos = text.find('{', end)
        except ValueError:
            pos = text.find('{', pos + 1)
    if best is None or ('code' not in best and FENCE.search(text) and len(best) == 0):
        block = FENCE.search(text)            # code sent as a code block instead of JSON
        if not block:
            raise ValueError('no readable JSON object in the answer; reply with one JSON object only')
        best = {'code': block.group(1)}
    return json.dumps(best, ensure_ascii=False)


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import auto_generate as ag
    import code_reel
    original, ask = ag.complete, ag.ask

    def complete(url, key, body):
        r, text = original(url, key, body)
        return r, (tidy(text) if r.status_code < 400 else text)

    def better_ask(prompt, check, size, avoid=None):
        if prompt.startswith('Plan the visuals'):
            prompt, size = prompt + BRAINSTORM, 5000
        elif prompt.startswith('You write JavaScript'):
            prompt = prompt.replace('return {scene, camera, update(t,p){...}}', 'return {subject, background, update(t,p){...}}')
            size = 5500
        return ask(prompt, check, size, avoid)

    ag.complete, ag.ask = complete, better_ask
    code_reel.API_3D = API_3D
    code_reel.API_2D += QUALITY_2D
    # Nemotron models first on NVIDIA, the others stay as fallbacks (the NVIDIA_TEXT_MODEL variable still overrides this)
    ag.NVIDIA_MODELS = tuple(sorted(ag.NVIDIA_MODELS, key=lambda m: 'nemotron' not in m))
    code_reel.generate(sys.argv[sys.argv.index('--out') + 1])


if __name__ == '__main__':
    main()
