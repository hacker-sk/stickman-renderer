#!/usr/bin/env python3
"""One small request to each first-choice model on each NVIDIA key, plus a picture test for the reviewer model.
Prints the result to the log and the run summary. Used by .github/workflows/auto_reels_code.yml."""
import base64
import os
import struct
import time
import zlib

import requests

import code_reel_run as base

URL = 'https://integrate.api.nvidia.com/v1/chat/completions'


def red_png(side=64):
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    rows = (b'\x00' + b'\xff\x00\x00' * side) * side
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', side, side, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))
    return 'data:image/png;base64,' + base64.b64encode(png).decode()


def test(key, model, content):
    start = time.time()
    try:
        r = requests.post(URL, headers={'Authorization': 'Bearer ' + key}, timeout=180,
                          json={'model': model, 'max_tokens': 2000, 'messages': [{'role': 'user', 'content': content}]})
        took = '%.0f s' % (time.time() - start)
        if r.status_code >= 400:
            return 'FAIL HTTP %s (%s) %s' % (r.status_code, took, r.text[:200].replace('\n', ' '))
        answer = str(r.json()['choices'][0]['message'].get('content') or '').split('</think>')[-1].strip()
        return 'OK (%s) answer: %s' % (took, answer[:80].replace('\n', ' ') or '(empty)')
    except Exception as ex:  # noqa
        return 'FAIL after %.0f s: %s' % (time.time() - start, str(ex)[:150])


def main():
    picture = [{'type': 'text', 'text': 'What colour is this picture? One word.'},
               {'type': 'image_url', 'image_url': {'url': red_png()}}]
    tests = [(m, 'text', 'Reply with the word ready.') for m in base.FIRST]
    tests.append((base.REVIEWERS[0], 'picture (should say red)', picture))
    lines = []
    for i, name in enumerate(('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3')):
        key = os.environ.get(name)
        if not key:
            continue
        for model, kind, content in tests:
            lines.append('key%d | %s | %s | %s' % (i + 1, model, kind, test(key, model, content)))
            print('[check]', lines[-1], flush=True)
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as fh:
            fh.write('### Model check\n\n' + '\n\n'.join(lines or ['no NVIDIA key set']) + '\n')


if __name__ == '__main__':
    main()
