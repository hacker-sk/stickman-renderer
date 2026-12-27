"""Picture review of the code reels: NVIDIA, then Groq, then OpenRouter. One picture per request. A model that answers with
any error is not asked again in this run (a bad key or a rate limit drops only that key; a per-minute limit of Groq is
waited out a few times). Nothing waits on a failed model.
Installed by code_reel_probe.py after code_reel_quality.py, whose look() and reviewers() it replaces."""
import json
import os
import re
import sys
import time

import requests

import code_reel_quality as q

GROQ = 'https://api.groq.com/openai/v1/chat/completions'
GROQ_MODELS = 'qwen/qwen3.8-27b'
GROQ_GAP = 45                # free Groq: 8000 tokens a minute for each model, one review was about 4800
KEY_ONLY = (401, 402, 429)   # errors that belong to the key, not to the model
GROQ_ANSWER = 500            # free Groq also allows only 1000 answer tokens a minute: asking for more is refused
RETRIES = 3                  # how often a rate-limited Groq model gets another turn before it is dropped
DROPPED = set()              # (key, model), shared by every review of the run
LIMITED = {}                 # (key, model) -> rate limits seen
FREE_AT = {}                 # (key, model) -> when Groq may be asked again without hitting its limit


def reviewers():
    e = os.environ.get
    out = [(q.NVIDIA, e(n), q.MAIN) for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3') if e(n)]
    if e('GROQ_API_KEY'):
        out += [(GROQ, e('GROQ_API_KEY'), m.strip()) for m in (e('GROQ_VISION_MODELS') or GROQ_MODELS).split(',') if m.strip()]
    if e('OPENROUTER_API_KEY'):
        models = e('OPENROUTER_VISION_MODELS') or 'google/gemma-4-31b-it:free,nvidia/nemotron-3.5-super-vl:free'
        out += [(q.OPENROUTER, e('OPENROUTER_API_KEY'), m.strip()) for m in models.split(',') if m.strip()]
    return out


def drop(url, key, model, only_key=False):
    for u, k, m in reviewers():
        if u == url and m == model and (k == key or not only_key):
            DROPPED.add((k, m))


def look(base, ag, sheet, line, deadline, memory=None):
    """(score, fixes) from the first vision model that answers, or None."""
    prompt = ('Three moments (start, middle, end) of one animated scene, left to right. Narration: %s\nJudge as a strict '
              'animation director: clear without sound, objects recognisable and where the narration says they are, nothing '
              'covering a face or a label, empty space, real change over time. Reply with JSON only: {"score": 1-10, '
              '"fixes": [up to 4 concrete drawing changes, each under 20 words]}.' % line)
    content = [{'type': 'text', 'text': prompt}, {'type': 'image_url', 'image_url': {'url': sheet}}]
    send = getattr(base, 'raw_stream', base.stream)

    while time.time() < deadline:
        alive = [p for p in reviewers() if p[1:] not in DROPPED and p[1:] not in ag.DEAD]
        if not alive:
            break
        ready = [p for p in alive if FREE_AT.get(p[1:], 0) <= time.time()]
        if not ready:   # only healthy Groq models are left and it is not their turn yet
            time.sleep(max(0.0, min(min(FREE_AT[p[1:]] for p in alive), deadline) - time.time()))
            continue
        url, key, model = ready[0]
        body = {'model': model, 'temperature': 0.2, 'max_tokens': 12000,
                'messages': [{'role': 'user', 'content': content}]}
        if url == GROQ:
            body.update(max_tokens=GROQ_ANSWER, reasoning_effort='none')
            FREE_AT[(key, model)] = time.time() + GROQ_GAP
        print('[review] asking %s' % model, flush=True)
        silence, base.SILENCE = base.SILENCE, q.SILENCE
        try:
            r, text = send(url, key, body)
            if r.status_code == 429 and url == GROQ and LIMITED.get((key, model), 0) < RETRIES:
                # a limit per minute, not a fault: others are asked first, it gets another turn after a minute
                LIMITED[(key, model)] = LIMITED.get((key, model), 0) + 1
                FREE_AT[(key, model)] = time.time() + 65
                print('[review] rate limit, again in a minute | %s' % model, flush=True)
                continue
            if r.status_code >= 400:
                print('[review] HTTP %s, dropped | %s | %s' % (r.status_code, model, str(getattr(r, 'text', ''))[:300]), flush=True)
                drop(url, key, model, r.status_code in KEY_ONLY)
                continue
            try:
                d = json.loads(base.tidy(text))
            except ValueError:   # a cut-off answer still has its score
                found = re.search(r'"score"\s*:\s*(\d+(?:\.\d+)?)', text)
                if not found:
                    raise
                d = {'score': found.group(1)}
            return float(d['score']), [str(f) for f in d.get('fixes') or []][:4]
        except (requests.RequestException, ValueError, KeyError, TypeError) as ex:
            if 'out of time' in str(ex):
                break
            print('[review] failed, dropped | %s | %s' % (model, str(ex)[:150]), flush=True)
            drop(url, key, model)
        finally:
            base.SILENCE = silence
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
    studio = sys.modules.get('__main__')
    if hasattr(studio, 'with_backup'):
        studio.ask = step_ask(base, ag, studio.ask)
