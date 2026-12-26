"""One memory of failed and limited models for every request of the code reel (writer, picture review, OpenRouter steps)."""
import sys
import time

import requests


def install(base, ag):
    send = base.stream
    base.raw_stream = send   # for the last review, which keeps its own memory of failures
    bad = set()   # (key, model, is_picture) not to be asked again in this run

    def stream(url, key, body):
        model = body['model']
        pair = (key, model)
        picture = isinstance(body['messages'][-1]['content'], list)
        nvidia = 'integrate.api.nvidia.com' in url
        if pair in ag.DEAD or ag.COOL.get(pair, 0) > time.time() or (key, model, picture) in bad:
            raise requests.ConnectionError('skipped: this model or key failed or is limited')
        try:
            r, text = send(url, key, body)
        except requests.RequestException as ex:
            if 'out of time' not in str(ex) and 'groq.com' not in url:
                bad.add((key, model, picture))
                orm = sys.modules.get('code_reel_openrouter')
                if orm and 'openrouter.ai' in url and not picture:
                    orm.GONE.add(model)
            raise
        code = r.status_code
        if nvidia and code >= 400:
            if code == 429 and ag.DAILY.search(r.text):
                ag.bench(key)
            elif code == 429:
                try:
                    wait = float(r.headers.get('retry-after') or 60)
                except ValueError:
                    wait = 60.0
                ag.bench(key, None, max(wait, 5) + 2)
            elif code in (401, 402):
                ag.bench(key)
            elif code >= 500:
                ag.COOL[pair] = time.time() + 120
            elif code in (403, 404, 410) or picture:
                bad.add((key, model, picture))
        return r, text

    base.stream = stream
