"""One memory of failed and limited models for every request of the code reel (writer, picture review, OpenRouter steps).
Also repairs the usual toolkit and shared kit slips in model-written code."""
import re
import sys
import time

import requests

import code_reel_order as order

# maths helpers live on H, not on T
WRONG_HELPER = re.compile(r'(?<![\w.$])T\.(lerp|clamp|R)\s*\(')
USES_T = re.compile(r'(?<![\w.$])T\.(seg|ease|back|at|cam|guy|draw|arrow|burst|particles|waves|hills|mesh|label|wipe)\s*\(')
HAS_T = re.compile(r'(?:\b(?:const|let|var)\s+|,\s*)T\s*=(?!=)')
BARE_DRAW = re.compile(r'(?<![\w.$])(draw[A-Z_]\w*)\s*\(')


def with_toolkit(code):
    """A scene that uses T without declaring it would fail to run: declare it."""
    code = WRONG_HELPER.sub(r'H.\1(', code)
    if USES_T.search(code) and not HAS_T.search(code):
        code = 'const T=H.T;\n' + code
    return code


def with_kit_calls(code, kit):
    """drawTree(...) in a scene, where drawTree is in the shared kit, becomes K.drawTree(...). A name that is nowhere
    stays as it is, so the model is told and asked again."""
    for name in set(BARE_DRAW.findall(code)):
        n = re.escape(name)
        own = re.search(r'\b(?:function|const|let|var)\s+%s\b|\{[^{}]*\b%s\b[^{}]*\}\s*=\s*K\b|(?<![\w.$])%s\s*=(?!=)'
                        % (n, n, n), code)
        if not own and re.search(r'\b%s\b' % n, kit):
            code = re.sub(r'(?<![\w.$])%s(?=\s*\()' % n, 'K.' + name, code)
    return code


def install(base, ag):
    import code_reel
    clean, plain = code_reel.clean, code_reel.check_code
    code_reel.clean = lambda code: with_toolkit(clean(code))

    def check_code(browser, kit=None):
        run = plain(browser, kit)
        if kit is None:
            return run
        return lambda d: run(dict(d, code=with_kit_calls(str(d.get('code') or ''), kit)))

    code_reel.check_code = check_code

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
            if 'out of time' not in str(ex) and 'groq.com' not in url and (picture or not order.silent(ag, url, key, model)):
                bad.add((key, model, picture))
                orm = sys.modules.get('code_reel_openrouter')
                if orm and 'openrouter.ai' in url and not picture:
                    orm.GONE.add(model)
            raise
        code = r.status_code
        if code < 400:
            order.answered(model)
        if nvidia and code >= 400:
            if code == 429 and ag.DAILY.search(r.text):
                ag.bench(key)
            elif code == 429:
                try:
                    wait = float(r.headers.get('retry-after') or 60)
                except ValueError:
                    wait = 60.0
                ag.COOL[pair] = max(ag.COOL.get(pair, 0), time.time() + max(wait, 5) + 2)   # this model alone
            elif code in (401, 402):
                ag.bench(key)
            elif code >= 500:
                ag.COOL[pair] = time.time() + 120
            elif code in (403, 404, 410) or picture:
                bad.add((key, model, picture))
        return r, text

    base.stream = stream
