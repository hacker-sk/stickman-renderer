#!/usr/bin/env python3
"""Auto reels: a free LLM (NVIDIA -> Groq -> OpenRouter) picks a topic from jobs/auto_genres.json and writes a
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


def providers():
    """Order: every NVIDIA model on every NVIDIA key, then Groq, then OpenRouter."""
    e = os.environ.get
    out = []
    keys = [e(n) for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3') if e(n)]
    models = (e('NVIDIA_TEXT_MODEL') or 'nvidia/nemotron-3-ultra-550b-a55b,z-ai/glm-5.3-flash,minimaxai/minimax-m3.1-flash').split(',')
    for model in models:
        for i, key in enumerate(keys):
            out.append(('nvidia-key%d' % (i + 1), 'https://integrate.api.nvidia.com/v1/chat/completions', key, model.strip()))
    if e('GROQ_API_KEY'):
        url = 'https://api.groq.com/openai/v1/chat/completions'
        out.append(('groq', url, e('GROQ_API_KEY'), e('GROQ_MODEL') or 'openai/gpt-oss-120b'))
        out.append(('groq-small', url, e('GROQ_API_KEY'), e('GROQ_MODEL_2') or 'openai/gpt-oss-20b'))
    if e('OPENROUTER_API_KEY'):
        out.append(('openrouter', 'https://openrouter.ai/api/v1/chat/completions', e('OPENROUTER_API_KEY'),
                    e('OPENROUTER_MODEL') or 'openrouter/free'))
    if not out:
        raise SystemExit('No text model key: add NVIDIA_API_KEY, GROQ_API_KEY or OPENROUTER_API_KEY in GitHub Secrets')
    return out


def ask(prompt, check, size):
    """Return check(parsed JSON) from the first provider that gives a usable answer. size = answer token limit."""
    errors = []
    for name, url, key, model in providers():
        if (key, model) in DEAD:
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
                r = requests.post(url, headers={'Authorization': 'Bearer ' + key}, json=body, timeout=150)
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
                    time.sleep(15)
                    continue
                text = r.json()['choices'][0]['message']['content'] or ''
                text = text.split('</think>')[-1]
                result = check(json.loads(text[text.index('{'):text.rindex('}') + 1]))
                print('[auto] answer from', name, model, flush=True)
                return result
            except requests.RequestException as ex:
                errors.append(name + ' ' + model + ': ' + str(ex)[:150])
                DEAD.add((key, model))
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


def check_story(total):
    def check(d):
        for k in ('title', 'description', 'hook', 'voice_style'):
            if not str(d.get(k) or '').strip():
                raise ValueError('missing ' + k)
        lines = [str(x).strip() for x in d.get('lines') or [] if str(x).strip()]
        if len(lines) != total:
            raise ValueError('lines must have exactly %d items, got %d' % (total, len(lines)))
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
                image['characters'] = 'Exactly %d figures. %s' % (len(who), ' '.join(who))
            image['style'] = style
            if sum(len(v) + 2 for v in image.values()) > 1950:
                raise ValueError('a shot is too long, write shorter fields')
            out.append(image)
        return out
    return check


def generate(out_path):
    cfg = load(CONFIG, {})
    genre = random.choice(cfg['genres'])
    used = [h.get('title', '') for h in load(HISTORY, [])][-30:]
    total = int(cfg.get('scenes') or 18)
    story = ask(
        'Invent a fresh topic and write a Hindi Instagram reel in this genre: %s.\n'
        'Do not repeat or closely resemble these: %s.\n'
        'Return JSON with: title, description (ending with a line of hashtags), mood (%s), hook (short Hindi opening line), '
        'voice_style (2 to 3 English lines on how the narrator should sound), '
        'lines (exactly %d short Hindi narration lines of 5 to 12 words, Devanagari only, no Latin letters, together one complete story '
        'of 45 to 60 seconds), characters (object: id -> one English sentence, at most 250 characters, fixing that recurring '
        'character\'s face, hair, build, clothes and colors; Indian looks and clothes; at most 3 characters).'
        % (genre, '; '.join(used) or 'none yet', '/'.join(MOODS), total), check_story(total), 4000)
    looks = story['characters']
    images = []
    for start in range(0, total, CHUNK):
        part = story['lines'][start:start + CHUNK]
        images += ask(
            'Story: %s\nCharacters: %s\nPlan one square picture for each of these %d narration lines, showing exactly what the line says, '
            'in Indian settings:\n%s\nReturn JSON {"shots": [...]} in the same order. Each shot: who (list of character ids visible), '
            'framing, action (poses, hands, faces), setting (foreground, background, objects, colors), light, mood. Plain English, '
            'positive words only, no text or signs in the picture, each field under 250 characters, each shot complete on its own.'
            % (' '.join(story['lines']), json.dumps(looks, ensure_ascii=False), len(part),
               '\n'.join('%d. %s' % (i + 1, x) for i, x in enumerate(part))),
            check_shots(len(part), looks, cfg['art_style']), 2500)
    mood = str(story.get('mood') or '').lower()
    pkg = {'title': story['title'], 'description': story['description'], 'hook': story['hook'],
           'mood': mood if mood in MOODS else 'emotional', 'voice_style': story['voice_style'],
           'art_style': 'auto reel', 'image_mode': cfg.get('image_mode') or 'cloudflare',
           'scenes': [{'narration': n, 'image': i} for n, i in zip(story['lines'], images)]}
    if pkg['image_mode'] == 'gemini_paid':
        pkg.update({'gemini_grid': 9, 'gemini_ratio': '1:1', 'gemini_mode': 'now'})
        if total % 9:
            raise SystemExit('gemini_paid needs "scenes" to be a multiple of 9')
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
