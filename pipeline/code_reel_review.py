"""Picture review of the code reels by Groq and NVIDIA vision models at the same time, each covering for the other; Groq
writes no code anywhere. One picture per request, one request at a time per key, paced to the free limits (Groq: 1000
answer tokens and 8000 tokens in all per minute). A rate-limited key rests while the others go on. Installed by
code_reel_probe.py after code_reel_quality.py, whose look() and reviewers() it replaces."""
import json
import os
import re
import threading
import time

import requests

import code_reel_quality as q
import code_reel_run

GROQ = 'https://api.groq.com/openai/v1/chat/completions'
NVIDIA = 'https://integrate.api.nvidia.com/v1/chat/completions'
GROQ_MODELS = 'qwen/qwen3.8-27b'
# tested with a picture at the start of the run, skipped if they cannot answer; used in this order when earlier ones fail
EXTRA = ('qwen/qwen3.5-397b-a17b', 'z-ai/glm-5.3-flash', 'thinkingmachines/inkling-2-small', 'thinkingmachines/inkling-2-mini')
GAP = {GROQ: 38, NVIDIA: 4}           # seconds between reviews on one key
ANSWER = {GROQ: 500, NVIDIA: 4000}    # max_tokens; above the per-minute limit Groq refuses the request outright
AT_ONCE = 4                           # reviews running together
DROPPED = set()   # (key, model), shared by every review of the run
FAULTS = {}
NEXT = {}         # (url, key) -> earliest time of its next request
BUSY = set()      # (url, key) with a request running
LOCK = threading.Lock()

# added at import time, so that the model check of code_reel_probe.py tests them too
code_reel_run.REVIEWERS += tuple(m for m in EXTRA if m not in code_reel_run.REVIEWERS)


def reviewers(base=None):
    """(url, key, model): Groq first, then NVIDIA on every key; the writer model judges last."""
    e = os.environ.get
    groq = [(GROQ, e('GROQ_API_KEY'), m.strip()) for m in (e('GROQ_VISION_MODELS') or GROQ_MODELS).split(',') if m.strip()]
    models = sorted((base or code_reel_run).REVIEWERS, key=lambda m: 'nemotron' in m)
    nvidia = [(NVIDIA, e(n), m) for m in models for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3')]
    return [p for p in groq + nvidia if p[1]]


def take(base, deadline):
    """A free reviewer, 'wait' if all are busy or resting, or None when nobody is left."""
    with LOCK:
        alive = [p for p in reviewers(base) if p[1:] not in DROPPED and NEXT.get(p[:2], 0) < deadline]
        if not alive:
            return None
        for p in alive:
            if p[:2] not in BUSY and NEXT.get(p[:2], 0) <= time.time():
                BUSY.add(p[:2])
                NEXT[p[:2]] = time.time() + GAP[p[0]]
                return p
        return 'wait'


def see(base, ag, prompt, picture, deadline):
    """The reviewer's answer as a dict, or None. Safe to call from several threads."""
    content = [{'type': 'text', 'text': prompt}, {'type': 'image_url', 'image_url': {'url': picture}}]
    send = getattr(base, 'raw_stream', base.stream)
    while time.time() < deadline:
        p = take(base, deadline)
        if p is None:
            break
        if p == 'wait':
            time.sleep(1)
            continue
        url, key, model = p
        body = {'model': model, 'temperature': 0.2, 'max_tokens': ANSWER[url], 'messages': [{'role': 'user', 'content': content}]}
        if url == GROQ:
            body['reasoning_effort'] = 'none'
        print('[review] asking %s' % model, flush=True)
        try:
            r, text = send(url, key, body)
            code = r.status_code
            if code == 429 and not ag.DAILY.search(r.text):
                try:
                    pause = float(r.headers.get('retry-after') or 60)
                except ValueError:
                    pause = 60.0
                print('[review] rate limit, this key rests %d seconds' % pause, flush=True)
                NEXT[p[:2]] = time.time() + max(pause, 5) + 1
                continue
            if code >= 400:
                print('[review] HTTP %s | %s | %s' % (code, model, str(r.text)[:200]), flush=True)
                if code < 500:
                    DROPPED.add((key, model))
                    continue
                raise ValueError('server error')
            try:
                answer = json.loads(base.tidy(text))
            except ValueError:   # a cut-off answer still has its score
                found = re.search(r'"score"\s*:\s*(\d+(?:\.\d+)?)', text)
                if not found:
                    raise
                answer = {'score': found.group(1)}
            FAULTS.pop((key, model), None)
            return answer
        except (requests.RequestException, ValueError, KeyError, TypeError) as ex:
            if 'out of time' in str(ex):
                break
            print('[review] failed | %s | %s' % (model, str(ex)[:150]), flush=True)
            FAULTS[(key, model)] = FAULTS.get((key, model), 0) + 1
            if FAULTS[(key, model)] >= 3 or isinstance(ex, requests.Timeout):   # a silent model is not waited for again
                DROPPED.add((key, model))
        finally:
            with LOCK:
                BUSY.discard(p[:2])
    return None


def look(base, ag, sheet, line, deadline, memory=None, idea=''):
    """(score, fixes) for one scene sheet, or None."""
    prompt = ('Three moments (start, middle, end) of one animated scene, left to right. Narration: %s\n%sScore 1-10: 9-10 '
              'the idea is obvious without sound and looks good; 7-8 clear, small flaws; 4-6 needs the narration or is '
              'cluttered; 1-3 random shapes, or the main thing is not recognisable. Also check: overlaps, things cut off '
              'or off screen, unreadable text, real change over time. Reply with JSON only: {"score": n, "fixes": [up to '
              '4 concrete drawing changes, each under 20 words]}.' % (line, 'Intended: %s\n' % idea if idea else ''))
    answer = see(base, ag, prompt, sheet, deadline)
    try:
        return float(answer['score']), [str(f) for f in answer.get('fixes') or []][:4]
    except (KeyError, TypeError, ValueError):
        return None


def step_ask(base, ag, ask):
    """The step-by-step path sends 4 pictures at once, too big for Groq: review them one by one instead."""
    def go(what, prompt, parse, size, think=True, models=None, images=(), tries=6):
        if what != 'picture review':
            return ask(what, prompt, parse, size, think, models, images, tries)
        deadline = min(base.UNTIL[0] or float('inf'), time.time() + 600)
        found = []
        for n, scene, line in re.findall(r'Picture (\d+) is scene (\d+)\. Narration: (.*?)\. Intended: ', prompt):
            verdict = look(base, ag, images[int(n) - 1], line, deadline)
            if verdict:
                q.SEEN[images[int(n) - 1]] = verdict
                found.append({'scene': int(scene), 'score': verdict[0], 'fixes': verdict[1]})
        if not found:
            raise SystemExit('no vision model answered')
        return parse(json.dumps({'scenes': found}, ensure_ascii=False))
    return go


def several_at_once():
    """The main path (code_reel_parallel.py) reviews in a pool of one thread: give that pool AT_ONCE threads."""
    import code_reel_parallel as par
    pool = par.ThreadPoolExecutor
    par.ThreadPoolExecutor = lambda max_workers: pool(max_workers=AT_ONCE if max_workers == 1 else max_workers)


def install(base, ag):
    q.reviewers, q.look = reviewers, look
    base.review_picture = q.noting_review(lambda ag_, sheet, line, shot: look(base, ag_, sheet, line, time.time() + 600))
    several_at_once()
    studio = __import__('sys').modules.get('__main__')
    if hasattr(studio, 'with_backup'):
        studio.ask = step_ask(base, ag, studio.ask)
