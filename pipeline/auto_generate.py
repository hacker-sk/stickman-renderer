#!/usr/bin/env python3
"""Auto reels: a free LLM (Groq -> OpenRouter -> NVIDIA) picks a topic from jobs/auto_genres.json and writes a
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
CHUNK = 5   # scenes per image-prompt call, to stay under small tokens-per-minute limits


def providers():
    e = os.environ.get
    out = []
    if e('GROQ_API_KEY'):
        url = 'https://api.groq.com/openai/v1/chat/completions'
        out.append(('groq', url, e('GROQ_API_KEY'), e('GROQ_MODEL') or 'openai/gpt-oss-120b'))
        out.append(('groq-small', url, e('GROQ_API_KEY'), e('GROQ_MODEL_2') or 'openai/gpt-oss-20b'))
    if e('OPENROUTER_API_KEY'):
        out.append(('openrouter', 'https://openrouter.ai/api/v1/chat/completions', e('OPENROUTER_API_KEY'),
                    e('OPENROUTER_MODEL') or 'openrouter/free'))
    if e('NVIDIA_API_KEY'):
        out.append(('nvidia', 'https://integrate.api.nvidia.com/v1/chat/completions', e('NVIDIA_API_KEY'),
                    e('NVIDIA_TEXT_MODEL') or 'openai/gpt-oss-120b'))
    if not out:
        raise SystemExit('No text model key: add GROQ_API_KEY, OPENROUTER_API_KEY or NVIDIA_API_KEY in GitHub Secrets')
    return out


def ask(prompt, check):
    """Return check(parsed JSON) from the first provider that gives a usable answer."""
    errors = []
    for name, url, key, model in providers():
        note = ''
        for attempt in (1, 2, 3):
            body = {'model': model, 'temperature': 0.8, 'max_tokens': 4500,
                    'messages': [{'role': 'system', 'content': 'Reply with one JSON object only.'},
                                 {'role': 'user', 'content': prompt + note}]}
            if name.startswith('groq') and 'gpt-oss' in model:
                body['reasoning_effort'] = 'low'
            try:
                r = requests.post(url, headers={'Authorization': 'Bearer ' + key}, json=body, timeout=180)
                if r.status_code == 429:
                    wait = float(r.headers.get('retry-after') or 65)
                    errors.append(name + ': rate limit')
                    if wait > 90:
                        break
                    time.sleep(wait + 2)
                    continue
                if r.status_code >= 400:
                    errors.append('%s: HTTP %s %s' % (name, r.status_code, r.text[:150]))
                    if r.status_code < 500:
                        break
                    time.sleep(20 * attempt)
                    continue
                text = r.json()['choices'][0]['message']['content'] or ''
                result = check(json.loads(text[text.index('{'):text.rindex('}') + 1]))
                print('[auto] answer from', name, model, flush=True)
                return result
            except Exception as ex:  # noqa
                errors.append(name + ': ' + str(ex)[:150])
                note = '\nYour last answer was rejected: ' + str(ex)[:200] + '. Fix it.'
                time.sleep(10)
        print('[auto] giving up on', name, errors[-1] if errors else '', flush=True)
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
    used = [h.get('title', '') for h in load(HISTORY, [])][-60:]
    total = int(cfg.get('scenes') or 18)
    story = ask(
        'Invent a fresh topic and write a Hindi Instagram reel in this genre: %s.\n'
        'Do not repeat or closely resemble these: %s.\n'
        'Return JSON with: title, description (ending with a line of hashtags), mood (%s), hook (short Hindi opening line), '
        'voice_style (2 to 3 English lines on how the narrator should sound), '
        'lines (exactly %d short Hindi narration lines of 5 to 12 words, Devanagari only, no Latin letters, together one complete story '
        'of 45 to 60 seconds), characters (object: id -> one English sentence, at most 250 characters, fixing that recurring '
        'character\'s face, hair, build, clothes and colors; Indian looks and clothes; at most 3 characters).'
        % (genre, '; '.join(used) or 'none yet', '/'.join(MOODS), total), check_story(total))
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
            check_shots(len(part), looks, cfg['art_style']))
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
