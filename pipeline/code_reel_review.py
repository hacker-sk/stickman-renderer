"""Picture review of the code reels with Groq's vision model only; Groq writes no code anywhere. One picture per request,
paced to the free limits (1000 answer tokens and 8000 tokens in all per minute). A rate limit is waited out, not treated
as a failure. Installed by code_reel_probe.py after code_reel_quality.py, whose look() and reviewers() it replaces."""
import json
import os
import re
import time

import requests

import code_reel_quality as q

GROQ = 'https://api.groq.com/openai/v1/chat/completions'
GROQ_MODELS = 'qwen/qwen3.8-27b'
GAP = 38          # seconds between reviews
ANSWER = 500      # max_tokens; above the per-minute limit Groq refuses the request outright
DROPPED = set()   # (key, model), shared by every review of the run
FAULTS = {}
NEXT = [0.0]      # earliest time of the next request


def reviewers():
    key = os.environ.get('GROQ_API_KEY')
    models = (os.environ.get('GROQ_VISION_MODELS') or GROQ_MODELS).split(',')
    return [(GROQ, key, m.strip()) for m in models if key and m.strip()]


def see(base, ag, prompt, picture, deadline):
    """The reviewer's answer as a dict, or None."""
    content = [{'type': 'text', 'text': prompt}, {'type': 'image_url', 'image_url': {'url': picture}}]
    send = getattr(base, 'raw_stream', base.stream)
    while time.time() < deadline:
        alive = [p for p in reviewers() if p[1:] not in DROPPED]
        if not alive or NEXT[0] >= deadline:
            break
        url, key, model = alive[0]
        time.sleep(max(0.0, NEXT[0] - time.time()))
        NEXT[0] = time.time() + GAP
        print('[review] asking %s' % model, flush=True)
        try:
            r, text = send(url, key, {'model': model, 'temperature': 0.2, 'max_tokens': ANSWER, 'reasoning_effort': 'none',
                                      'messages': [{'role': 'user', 'content': content}]})
            code = r.status_code
            if code == 429 and not ag.DAILY.search(r.text):
                try:
                    pause = float(r.headers.get('retry-after') or 60)
                except ValueError:
                    pause = 60.0
                print('[review] rate limit, waiting %d seconds' % pause, flush=True)
                NEXT[0] = time.time() + max(pause, 5) + 1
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
            FAULTS.pop(model, None)
            return answer
        except (requests.RequestException, ValueError, KeyError, TypeError) as ex:
            if 'out of time' in str(ex):
                break
            print('[review] failed | %s | %s' % (model, str(ex)[:150]), flush=True)
            FAULTS[model] = FAULTS.get(model, 0) + 1
            if FAULTS[model] >= 3:
                DROPPED.add((key, model))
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


def install(base, ag):
    q.reviewers, q.look = reviewers, look
    base.review_picture = q.noting_review(lambda ag_, sheet, line, shot: look(base, ag_, sheet, line, time.time() + 600))
    studio = __import__('sys').modules.get('__main__')
    if hasattr(studio, 'with_backup'):
        studio.ask = step_ask(base, ag, studio.ask)
