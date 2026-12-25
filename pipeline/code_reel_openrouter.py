#!/usr/bin/env python3
"""Entry point of the code reels workflow: OpenRouter first (Nemotron 3 Ultra, then GLM 5.3, both free), then the
usual order of code_reel_run.py. Free OpenRouter limits: 20 requests a minute, 50 a day (1000 a day once 10 credits
were ever bought). Calls are spaced out, a per-minute limit is waited out, and a used-up daily limit moves the run on to
the other providers.

  python pipeline/code_reel_openrouter.py --out DIR
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_generate as ag  # noqa: E402
import code_reel  # noqa: E402
import code_reel_probe as probe  # noqa: E402  (also loads code_reel_split and code_reel_run)
import code_reel_run as base  # noqa: E402

URL = 'https://openrouter.ai/api/v1/chat/completions'
DEFAULT = 'nvidia/nemotron-3-ultra-550b-a55b:free,z-ai/glm-5.3:free'
MODELS = [m.strip() for m in (os.environ.get('OPENROUTER_MODELS') or DEFAULT).split(',') if m.strip()]
GAP = 3.5   # seconds between OpenRouter calls, about 17 a minute
LAST_CALL = [0.0]
plain_stream = base.stream
plain_providers = ag.providers


def paced_stream(url, key, body):
    if url != URL:
        return plain_stream(url, key, body)
    # both are reasoning models: thinking uses answer tokens, so give double room
    body = dict(body, max_tokens=min(body.get('max_tokens', 4000) * 2, 32000))
    for attempt in range(3):
        time.sleep(max(0.0, LAST_CALL[0] + GAP - time.time()))
        LAST_CALL[0] = time.time()
        r, text = plain_stream(url, key, body)
        if r.status_code != 429 or attempt == 2 or ag.DAILY.search(r.text):
            break
        try:
            wait = float(r.headers.get('retry-after') or 30)
        except ValueError:
            wait = 30.0
        if wait > 90:
            break
        print('[openrouter] rate limit, waiting %d seconds | %s' % (wait, body['model']), flush=True)
        time.sleep(wait + 1)
    return r, text


def without_openrouter():
    """For the model check: it must not spend the small daily OpenRouter quota."""
    out = plain_providers()
    return [p for p in out if p[0] != 'openrouter'] or out


def openrouter_first(run):
    def go(*args):
        others = ag.providers   # the order set by code_reel_run.main

        def providers():
            key = os.environ.get('OPENROUTER_API_KEY')
            first = [('openrouter', URL, key, m) for m in MODELS] if key else []
            return first + [p for p in others() if p[0] != 'openrouter']

        ag.providers = providers
        if os.environ.get('OPENROUTER_API_KEY'):
            print('[openrouter] first:', ', '.join(MODELS), flush=True)
        else:
            print('[openrouter] OPENROUTER_API_KEY is not set, using the other providers', flush=True)
        return run(*args)
    return go


base.stream = paced_stream
base.direct_2d = openrouter_first(base.direct_2d)
code_reel.generate = openrouter_first(code_reel.generate)
ag.providers = without_openrouter

if __name__ == '__main__':
    probe.main()
