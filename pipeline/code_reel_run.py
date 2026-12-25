#!/usr/bin/env python3
"""Entry point of the code reels workflow: code_reel.py with tolerant reading of model answers and Nemotron first on NVIDIA.
auto_generate.py stops with 'substring not found' when an answer has no JSON; here the answer is repaired or the model
is told what was wrong. The other workflows are not touched.

  python pipeline/code_reel_run.py --out DIR
"""
import json
import os
import re
import sys

FENCE = re.compile(r'```[a-zA-Z]*[ \t]*\n(.*?)```', re.S)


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
    original = ag.complete

    def complete(url, key, body):
        r, text = original(url, key, body)
        return r, (tidy(text) if r.status_code < 400 else text)

    ag.complete = complete
    # Nemotron models first on NVIDIA, the others stay as fallbacks (the NVIDIA_TEXT_MODEL variable still overrides this)
    ag.NVIDIA_MODELS = tuple(sorted(ag.NVIDIA_MODELS, key=lambda m: 'nemotron' not in m))
    code_reel.generate(sys.argv[sys.argv.index('--out') + 1])


if __name__ == '__main__':
    main()
