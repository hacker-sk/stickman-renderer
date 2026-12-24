#!/usr/bin/env python3
"""Auto reels: a free LLM (Groq -> NVIDIA -> OpenRouter) picks a topic from jobs/auto_genres.json and writes a
normal shorts package (see pipeline/package.py). Used only by .github/workflows/auto_reels.yml.

  python pipeline/auto_generate.py --out /tmp/package.json      make a package
  python pipeline/auto_generate.py --record /tmp/package.json   remember its title so it is not repeated
"""
import argparse
import json
import os
import random
import sys
import time

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
CONFIG = os.path.join(ROOT, 'jobs', 'auto_genres.json')
HISTORY = os.path.join(ROOT, 'state', 'auto_history.json')
MOODS = ('motivational', 'emotional', 'neutral')
CHUNK = 3   # scenes per image-prompt call: small requests fail less and fit small limits
DEAD = set()   # (key, model) pairs that are unusable for the rest of this run
LAST = {'model': ''}   # model that gave the latest accepted answer
NVIDIA_MODELS = ('moonshotai/kimi-k3.1-pro', 'minimaxai/minimax-m3.1-flash', 'z-ai/glm-5.3-flash',
                 'nvidia/nemotron-3.5-super-vl-120b-a12b', 'stepfun-ai/step-5-preview',
                 'nvidia/nemotron-3.5-lightning-30b-a3b', 'nvidia/nemotron-3-ultra-550b-a55b')
IDLE_LIMIT = 180   # seconds with no data at all before giving up on a model
TOTAL_LIMIT = 900  # seconds for one whole answer


def complete(url, key, body):
    """Streamed chat call (a slow but working model does not time out). Returns (response, text)."""
    r = requests.post(url, headers={'Authorization': 'Bearer ' + key}, json=dict(body, stream=True), timeout=IDLE_LIMIT, stream=True)
    if r.status_code >= 400:
        return r, ''
    end = time.time() + TOTAL_LIMIT
    parts = []
    for line in r.iter_lines():
        if time.time() > end:
            raise requests.Timeout('answer took longer than %d seconds' % TOTAL_LIMIT)
        if not line.startswith(b'data:'):
            continue
        data = line[5:].strip()
        if data == b'[DONE]':
            break
        for c in json.loads(data).get('choices') or []:
            parts.append((c.get('delta') or {}).get('content') or '')
    return r, ''.join(parts)


def providers():
    """Order: Groq, then every NVIDIA model on every NVIDIA key, then OpenRouter."""
    e = os.environ.get
    out = []
    if e('GROQ_API_KEY'):
        url = 'https://api.groq.com/openai/v1/chat/completions'
        out.append(('groq', url, e('GROQ_API_KEY'), e('GROQ_MODEL') or 'openai/gpt-oss-120b'))
        if e('GROQ_MODEL_2'):
            out.append(('groq-2', url, e('GROQ_API_KEY'), e('GROQ_MODEL_2')))
    keys = [e(n) for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3') if e(n)]
    models = (e('NVIDIA_TEXT_MODEL') or ','.join(NVIDIA_MODELS)).split(',')
    for model in models:
        for i, key in enumerate(keys):
            out.append(('nvidia-key%d' % (i + 1), 'https://integrate.api.nvidia.com/v1/chat/completions', key, model.strip()))
    if e('OPENROUTER_API_KEY'):
        out.append(('openrouter', 'https://openrouter.ai/api/v1/chat/completions', e('OPENROUTER_API_KEY'),
                    e('OPENROUTER_MODEL') or 'openrouter/free'))
    if not out:
        raise SystemExit('No text model key: add NVIDIA_API_KEY, GROQ_API_KEY or OPENROUTER_API_KEY in GitHub Secrets')
    return out


def ask(prompt, check, size, avoid=None):
    """Return check(parsed JSON) from the first provider that gives a usable answer. size = answer token limit.
    avoid = a model to skip, so that a review comes from a different model than the draft."""
    errors = []
    for name, url, key, model in providers():
        if (key, model) in DEAD or model == avoid:
            continue
        note = ''
        for attempt in (1, 2):
            # reasoning models spend answer tokens on thinking, so NVIDIA gets double room; Groq is kept small for its per-minute limit
            body = {'model': model, 'temperature': 0.8, 'max_tokens': size * 2 if name.startswith('nvidia') else size,
                    'messages': [{'role': 'system', 'content': 'Reply with one JSON object only.'},
                                 {'role': 'user', 'content': prompt + note}]}
            if name.startswith('groq') and 'gpt-oss' in model:
                body['reasoning_effort'] = 'low'
            try:
                r, text = complete(url, key, body)
                if r.status_code == 429:
                    errors.append(name + ' ' + model + ': rate limit')
                    wait = float(r.headers.get('retry-after') or 65)
                    if name.startswith('nvidia') or wait > 90 or attempt == 2:
                        break
                    time.sleep(wait + 2)
                    continue
                if r.status_code >= 400:
                    errors.append('%s %s: HTTP %s %s' % (name, model, r.status_code, r.text[:150]))
                    if r.status_code in (401, 402, 403, 404, 410):
                        DEAD.add((key, model))
                    if r.status_code < 500:
                        break
                    if name.startswith('nvidia'):
                        break
                    time.sleep(15)
                    continue
                text = text.split('</think>')[-1]
                result = check(json.loads(text[text.index('{'):text.rindex('}') + 1]))
                print('[auto] answer from', name, model, flush=True)
                LAST['model'] = model
                return result
            except requests.RequestException as ex:
                errors.append(name + ' ' + model + ': ' + str(ex)[:150])
                if attempt == 1 and not name.startswith('nvidia'):
                    print('[auto] no reply yet, trying once more:', name, model, flush=True)
                    time.sleep(30)
                    continue
                # no reply: it is slow for every key, so skip it on all of them
                DEAD.update((k, m) for _, _, k, m in providers() if m == model)
                break
            except Exception as ex:  # noqa
                errors.append(name + ' ' + model + ': ' + str(ex)[:150])
                note = '\nYour last answer was rejected: ' + str(ex)[:200] + '. Fix it.'
                time.sleep(3)
        print('[auto] moving on from', name, model, '|', errors[-1] if errors else '', flush=True)
    raise SystemExit('Every text provider failed: ' + ' | '.join(errors[-8:]))


def load(path, default):
    try:
        with open(path, encoding='utf-8') as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def check_story(gemini):
    def check(d):
        for k in ('title', 'description', 'hook', 'voice_style'):
            if not str(d.get(k) or '').strip():
                raise ValueError('missing ' + k)
        lines = [str(x).strip() for x in d.get('lines') or [] if str(x).strip()]
        if gemini and len(lines) not in (9, 18):
            raise ValueError('lines must have exactly 9 or 18 items, got %d' % len(lines))
        if not 8 <= len(lines) <= 22:
            raise ValueError('lines must have 8 to 22 items, got %d' % len(lines))
        if any(c.isascii() and c.isalpha() for x in lines for c in x):
            raise ValueError('lines must be pure Devanagari')
        if not isinstance(d.get('characters'), dict):
            raise ValueError('characters must be an object')
        d['lines'] = lines
        return d
    return check


def check_shots(count, looks, style):
    def check(d):
        shots = d.get('shots') or []
        if len(shots) != count:
            raise ValueError('shots must have exactly %d items' % count)
        out = []
        for s in shots:
            image = {k: str(s.get(k) or '').strip() for k in ('framing', 'action', 'setting', 'light', 'mood')}
            if not image['action'] or not image['setting']:
                raise ValueError('every shot needs action and setting')
            who = [str(looks[i]) for i in s.get('who') or [] if i in looks]
            if who:
                image['characters'] = 'Exactly %d main subjects. %s' % (len(who), ' '.join(who))
            image['style'] = style
            if sum(len(v) + 2 for v in image.values()) > 1950:
                raise ValueError('a shot is too long, write shorter fields')
            out.append(image)
        return out
    return check


def show_models():
    """Log what NVIDIA lists, so a failed run shows which model names exist. Never fails the run."""
    try:
        r = requests.get('https://integrate.api.nvidia.com/v1/models', timeout=30,
                         headers={'Authorization': 'Bearer ' + os.environ.get('NVIDIA_API_KEY', '')})
        print('[auto] NVIDIA lists:', ', '.join(m['id'] for m in r.json()['data']), flush=True)
    except Exception as ex:  # noqa
        print('[auto] could not list NVIDIA models:', str(ex)[:100], flush=True)


def review(story, gemini):
    """An editor pass improves the draft. gpt-oss-120b may review its own draft; other models are reviewed by a different one."""
    draft = {k: story.get(k) for k in ('title', 'description', 'mood', 'hook', 'voice_style', 'lines', 'characters')}
    try:
        return ask(
            'You are a tough editor of short Hindi videos. Here is a draft:\n%s\n'
            'Judge it as a viewer who can swipe away at any moment: is the opening impossible to skip, does every line earn its place, '
            'does it sound like natural spoken Hindi, is the ending worth the wait, and is every fact well established? '
            'Rewrite whatever is weak. Keep the idea and the form that the writer chose: do not push it into a template or a standard '
            'structure. If it is already strong, change little.\n'
            'Return JSON with the same keys. lines stay Devanagari only, no Latin letters or digits, %s.'
            % (json.dumps(draft, ensure_ascii=False), 'exactly 9 or 18 lines' if gemini else '8 to 22 lines'),
            check_story(gemini), 4000, avoid=None if 'gpt-oss-120b' in LAST['model'] else LAST['model'])
    except SystemExit as ex:
        print('[auto] review skipped, keeping the draft |', str(ex)[:200], flush=True)
        return story


def generate(out_path):
    cfg = load(CONFIG, {})
    show_models()
    genre = random.choice(cfg['genres'])
    used = [h.get('title', '') for h in load(HISTORY, [])][-30:]
    gemini = cfg.get('image_mode') == 'gemini_paid'
    story = ask(
        'Write a Hindi short video script for Instagram Reels and YouTube Shorts on a fresh, specific topic from this area: %s.\n'
        'Do not repeat or closely resemble these: %s.\n'
        'There is NO fixed format, structure or type of script. Let this particular topic decide its own form, voice, point of view, '
        'order and ending; it may or may not be a story, and you may invent a form nobody has used. The only goal is that a viewer '
        'cannot stop watching and feels the time was well spent. Before writing, think of at least three very different ways to '
        'open and tell it, then use the strongest. Use only well established, true facts; leave out anything you are unsure of.\n'
        'Choose the length the idea needs: about 30 seconds (8 to 11 lines), 45 seconds (12 to 16) or 60 seconds (17 to 22).%s\n'
        'Return JSON with: title, description (ending with a line of hashtags), mood (%s), hook (short Hindi opening line), '
        'voice_style (2 to 3 English lines on how the narrator should sound for this script), '
        'lines (short Hindi narration lines of 5 to 12 words, Devanagari only, no Latin letters or digits), '
        'characters (object: id -> one English sentence, at most 250 characters, fixing the look of each recurring person, animal or '
        'thing; people have Indian looks unless the topic needs others; at most 3; empty object if none).'
        % (genre, '; '.join(used) or 'none yet', ' Use exactly 9 or 18 lines.' if gemini else '', '/'.join(MOODS)),
        check_story(gemini), 4000)
    story = review(story, gemini)
    total = len(story['lines'])
    looks = story['characters']
    images = []
    for start in range(0, total, CHUNK):
        part = story['lines'][start:start + CHUNK]
        images += ask(
            'Story: %s\nCharacters: %s\nPlan one square picture for each of these %d narration lines, showing exactly what the line says, '
            'in settings that truly fit the line (space, wild nature, the past); everyday scenes look Indian. Direct each shot like a '
            'film director: pick the camera distance and angle that serve that moment, and do not repeat the same view in a row:\n%s\n'
            'Return JSON {"shots": [...]} in the same order. Each shot: who (list of character ids visible), '
            'framing, action (poses, hands, faces), setting (foreground, background, objects, colors), light, mood. Plain English, '
            'positive words only, no text or signs in the picture, each field under 250 characters, each shot complete on its own.'
            % (' '.join(story['lines']), json.dumps(looks, ensure_ascii=False), len(part),
               '\n'.join('%d. %s' % (i + 1, x) for i, x in enumerate(part))),
            check_shots(len(part), looks, cfg['art_style']), 2500)
    mood = str(story.get('mood') or '').lower()
    pkg = {'title': story['title'], 'description': story['description'], 'hook': story['hook'],
           'mood': mood if mood in MOODS else 'emotional', 'voice_style': story['voice_style'],
           'art_style': 'auto reel', 'bgm': False, 'image_mode': cfg.get('image_mode') or 'cloudflare',
           'scenes': [{'narration': n, 'image': i} for n, i in zip(story['lines'], images)]}
    if pkg['image_mode'] == 'gemini_paid':
        pkg.update({'gemini_grid': 9, 'gemini_ratio': '1:1', 'gemini_mode': 'now'})
    from pipeline import package
    raw = json.dumps(pkg, ensure_ascii=False)
    package.parse(raw)   # same checks as the main shorts
    with open(out_path, 'w', encoding='utf-8') as fh:
        fh.write(raw)
    print('[auto] package ready:', genre, '|', pkg['title'])


def record(path):
    hist = load(HISTORY, [])
    hist.append({'title': load(path, {}).get('title', ''), 'at': time.strftime('%Y-%m-%d')})
    with open(HISTORY, 'w', encoding='utf-8') as fh:
        json.dump(hist[-200:], fh, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out')
    ap.add_argument('--record')
    a = ap.parse_args()
    record(a.record) if a.record else generate(a.out)
