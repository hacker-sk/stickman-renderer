#!/usr/bin/env python3
"""Quick check of every model at the same time, then code_reel_split.py. A model that returns an error or sends nothing within
PROBE seconds is skipped for the whole run. A rate limit (429) does not count as broken.

  python pipeline/code_reel_probe.py --out DIR
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_generate as ag  # noqa: E402
import check_models  # noqa: E402
import code_library  # noqa: E402
import code_reel  # noqa: E402
import code_reel_chain  # noqa: E402
import code_reel_fixes  # noqa: E402
import code_reel_guard  # noqa: E402
import code_reel_parallel  # noqa: E402
import code_reel_quality  # noqa: E402
import code_reel_review  # noqa: E402
import code_reel_split  # noqa: E402,F401  (sets base.direct_2d)
import code_reel_run as base  # noqa: E402

code_reel_guard.install(base, ag)

PROBE = 90   # seconds to wait for the first sign of output
NVIDIA = 'https://integrate.api.nvidia.com/v1/chat/completions'


def probe(url, key, model, content):
    """(works, note). Stops at the first piece of the answer."""
    start = time.time()
    try:
        with requests.post(url, headers={'Authorization': 'Bearer ' + key}, timeout=PROBE, stream=True,
                           json={'model': model, 'max_tokens': 64, 'stream': True,
                                 'messages': [{'role': 'user', 'content': content}]}) as r:
            if r.status_code == 429:
                return True, 'rate limited now, kept'
            if r.status_code >= 400:
                return False, 'HTTP %s' % r.status_code
            for line in r.iter_lines():
                if line.startswith(b'data:') and line[5:].strip() != b'[DONE]':
                    data = json.loads(line[5:].strip())
                    if data.get('error'):
                        return False, str(data['error'])[:150]
                    if data.get('choices'):
                        return True, 'answered in %.0f s' % (time.time() - start)
                if time.time() - start > PROBE:
                    break
        return False, 'no output'
    except Exception as ex:  # noqa
        return False, str(ex)[:150]


def full_screen():
    """Tell the writers about the layout of polish.js: no caption bars, a title over the first scenes."""
    code_reel.API_2D = code_reel.API_2D.replace(
        'Draw only between y=240 and y=1390 (captions are drawn outside it).',
        'The frame is 1920 tall and fully visible, with no captions: keep the action between y=240 and y=1390. The '
        'background and ground continue to y=1920 in the colours of the scene. Kit drawings of creatures have their real '
        'body shape and are at least 350px across at scale 1.')
    code_reel_chain.SCENE_RULES += (
        '\n- The video is full screen. Never paint a separate dark block, band or panel in the lower part.'
        '\n- The main character or object is drawn large, at least 450px and at most 850px wide or tall (enlarge a small '
        'kit drawing with T.at, shrink one that would fill the frame), with the real body shape a viewer recognises at once.'
        '\n- Glass and water are see-through (rgba with alpha 0.3 or less), never a solid block.'
        '\n- A title covers y 230..620 in the first two scenes: put no text or faces there in those scenes.')


def variety():
    """Tell the writers about the groups, the different characters and the drawing styles of the library."""
    groups = 'crowd cheering students villagers family friends queue audience'
    code_library.HOW += (
        ' Never show many people by repeating one character: use a group (%s and the other plural names in who: scale '
        'about 1, {n,pose,face}) or different names; A.who("person",x,y,s,{v:1}) is a different individual for every v. '
        'The places chalkboard blueprint comic parchment madhubani warli neon spotstage are drawing styles: use one when '
        'it suits the story.' % groups)
    code_library.SHORT_HOW += ' Many people: a group (%s; scale 1), never one character repeated.' % groups


def main():
    keys = [os.environ.get(n) for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3') if os.environ.get(n)]
    text = {(url, key, model) for name, url, key, model in ag.providers() if not name.startswith('groq')}
    text |= {(NVIDIA, key, model) for key in keys for model in base.FIRST}
    picture = [{'type': 'text', 'text': 'What colour is this picture? One word.'},
               {'type': 'image_url', 'image_url': {'url': check_models.red_png()}}]
    jobs = [(url, key, model, 'text') for url, key, model in sorted(text)]
    jobs += [(NVIDIA, key, model, 'picture') for key in keys for model in base.REVIEWERS]
    with ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        results = list(pool.map(lambda j: probe(j[0], j[1], j[2], picture if j[3] == 'picture' else 'Say ready.'), jobs))

    lines, dead, seeing = [], set(), set()
    for (url, key, model, kind), (works, note) in zip(jobs, results):
        who = 'key%d' % (keys.index(key) + 1) if key in keys else url.split('/')[2]
        lines.append('%s | %s | %s | %s | %s' % (who, model, kind, 'OK' if works else 'SKIP', note))
        print('[probe]', lines[-1], flush=True)
        if kind == 'picture':
            if works:
                seeing.add(model)
        elif not works:
            dead.add((key, model))

    # if every model failed, the check itself may be at fault: then skip nothing
    if len(dead) < len(text):
        ag.DEAD.update(dead)
    if keys:
        base.REVIEWERS = tuple(m for m in base.REVIEWERS if m in seeing)
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as fh:
            fh.write('### Model check\n\n' + '\n\n'.join(lines) + '\n')
    variety()
    code_library.attach(code_reel)
    code_reel_chain.install(base, ag, code_reel)
    code_reel_quality.install(base, ag, code_reel)
    code_reel_review.install(base, ag)
    code_reel_parallel.page(code_reel)
    code_reel_fixes.install(code_reel)
    full_screen()
    code_reel_parallel.install(base, ag, code_reel)
    base.main()


if __name__ == '__main__':
    main()
