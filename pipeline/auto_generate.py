#!/usr/bin/env python3
"""Auto reels: a free LLM (Groq -> NVIDIA -> OpenRouter) picks a topic from jobs/auto_genres.json and writes a
normal shorts package (see pipeline/package.py). Used only by .github/workflows/auto_reels.yml.

Stages: topic brief -> script -> editor review -> picture plan -> picture check.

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
RULES = os.path.join(ROOT, 'jobs', 'auto_script_rules.md')
EXAMPLES = os.path.join(ROOT, 'jobs', 'auto_script_examples.md')
HISTORY = os.path.join(ROOT, 'state', 'auto_history.json')
MOODS = ('motivational', 'emotional', 'neutral')
CHUNK = 4   # scenes per image-prompt call: small requests fail less and fit small limits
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
        for attempt in (1, 2, 3):   # 3rd try only for Groq's per-minute limit
            # reasoning models spend answer tokens on thinking, so NVIDIA gets double room; Groq is kept small for its per-minute limit
            body = {'model': model, 'temperature': 0.8, 'max_tokens': size * 2 if name.startswith('nvidia') else size,
                    'messages': [{'role': 'system', 'content': 'Reply with one JSON object only.'},
                                 {'role': 'user', 'content': prompt + note}]}
            if name.startswith('groq'):
                # Groq counts prompt + answer room against 8000 tokens a minute, so a long prompt leaves less room
                body['max_tokens'] = min(size, max(2500, 7800 - len(prompt + note) // 3))
            if name.startswith('groq') and 'gpt-oss' in model:
                body['reasoning_effort'] = 'medium' if size >= 3500 else 'low'   # more thought for scripts
            try:
                r, text = complete(url, key, body)
                if r.status_code == 429:
                    errors.append(name + ' ' + model + ': rate limit')
                    wait = float(r.headers.get('retry-after') or 65)
                    if name.startswith('nvidia') or wait > 90 or attempt == 3:
                        break
                    time.sleep(wait + 2)
                    continue
                if r.status_code >= 400:
                    errors.append('%s %s: HTTP %s %s' % (name, model, r.status_code, r.text[:150]))
                    if r.status_code in (401, 402, 403, 404, 410):
                        DEAD.add((key, model))
                    if r.status_code < 500 or attempt > 1:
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
                if attempt > 1:
                    break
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


def check_brief(d):
    for k in ('topic', 'question', 'why_watch', 'approach'):
        if not str(d.get(k) or '').strip():
            raise ValueError('missing ' + k)
    if not isinstance(d.get('facts'), list) or not d['facts']:
        raise ValueError('facts must be a non-empty list')
    return d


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
        if any(c.isascii() and c.isalpha() for c in str(d['hook'])):
            raise ValueError('hook must be in Devanagari')
        if len(str(d['voice_style'])) < 200:
            raise ValueError('voice_style is too short, describe the delivery in detail')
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


PICTURE_RULES = (
    'PICTURE RULES: In "means" first write, in one English sentence, what is physically true in this line. Then describe only real, '
    'visible things that show it. The image model is literal, so never write a metaphor or a term that names another object: a '
    '"freshwater lens" is a pale layer of river water floating on dark blue salt water, not a glass lens. Show hidden things '
    '(under sea, inside the body or earth) as a side cut-away view. One clear main subject. Fit the place and era; everyday scenes '
    'look Indian. Vary camera distance and angle. who = list of visible character ids. Plain English, positive words only, no text, '
    'letters, labels or signs, each field under 220 characters, each shot complete on its own.')


def check_shots_raw(count):
    def check(d):
        shots = d.get('shots') or []
        if len(shots) != count or not all(isinstance(s, dict) and s.get('action') and s.get('setting') for s in shots):
            raise ValueError('shots must have exactly %d items, each with action and setting' % count)
        return shots
    return check


def show_models():
    """Log what NVIDIA lists, so a failed run shows which model names exist. Never fails the run."""
    try:
        r = requests.get('https://integrate.api.nvidia.com/v1/models', timeout=30,
                         headers={'Authorization': 'Bearer ' + os.environ.get('NVIDIA_API_KEY', '')})
        print('[auto] NVIDIA lists:', ', '.join(m['id'] for m in r.json()['data']), flush=True)
    except Exception as ex:  # noqa
        print('[auto] could not list NVIDIA models:', str(ex)[:100], flush=True)


def rules():
    with open(RULES, encoding='utf-8') as fh:
        return fh.read()


def examples(count=2):
    """A few random sample scripts, to show the writer different ways of telling. Never fails the run."""
    try:
        with open(EXAMPLES, encoding='utf-8') as fh:
            parts = ['## ' + p.strip() for p in fh.read().split('\n## ')[1:]]
    except OSError:
        return ''
    if not parts:
        return ''
    return ('EXAMPLES of good storytelling. Learn their clarity and variety; do not copy their topic, opening, structure or ending. '
            'The rules above win on language: your lines stay in Devanagari with no Latin letters or digits.\n'
            + '\n\n'.join(random.sample(parts, min(count, len(parts)))))


VOICE_BRIEF = ('voice_style (English, 50 to 80 words, written for this exact script: the feeling of the opening, how the emotion builds and '
               'turns, where to slow down or pause, which moments get weight, wonder or tension, and how the last line lands; a warm, '
               'deep storyteller of a real science channel, never an advert or news reader)')


def make_brief(genre, used, recent):
    """Understand the topic before writing. Returns None if no provider answers, and the writer then works from the genre."""
    try:
        return ask(
            'You plan short educational and entertainment videos. Area: %s.\nDo not repeat or closely resemble these titles: %s.\n'
            'Think of several specific topics in this area and keep the one a viewer would most want to see. Then decide how this '
            'particular subject is best told. There is no list of formats and no required structure: the approach must come from the '
            'subject itself, and you may invent one. Approaches used recently, so choose something different: %s.\n'
            'Return JSON with: topic, question (what the viewer will wonder), why_watch, facts (3 to 6 well established facts; leave '
            'out anything you are unsure of), approach (a short name, then how the telling opens, moves and ends).'
            % (genre, '; '.join(used) or 'none yet', '; '.join(recent) or 'none yet'),
            check_brief, 2000)
    except SystemExit as ex:
        print('[auto] brief skipped |', str(ex)[:200], flush=True)
        return None


def review(story, gemini):
    """An editor pass improves the draft. gpt-oss-120b may review its own draft; other models are reviewed by a different one."""
    draft = {k: story.get(k) for k in ('title', 'description', 'mood', 'format', 'hook', 'voice_style', 'lines', 'characters')}
    try:
        better = ask(
            'You are a strict editor of a Hindi science and entertainment channel.\n%s\nDraft:\n%s\n'
            'Check it line by line against the rules. Rewrite every line that is weak, bookish, disconnected, repeated or unsure, and make '
            'the voice_style specific to this script (50 to 80 English words). Keep the idea and the approach the writer chose: do not '
            'push it into a standard structure. Keep what is already strong.\n'
            'Return JSON with the same keys. lines and hook in Devanagari only, %s.'
            % (rules(), json.dumps(draft, ensure_ascii=False), 'exactly 9 or 18 lines' if gemini else '8 to 22 lines'),
            check_story(gemini), 3800, avoid=None if 'gpt-oss-120b' in LAST['model'] else LAST['model'])
        better['format'] = better.get('format') or story.get('format')
        return better
    except SystemExit as ex:
        print('[auto] review skipped, keeping the draft |', str(ex)[:200], flush=True)
        return story


def generate(out_path):
    cfg = load(CONFIG, {})
    show_models()
    genre = random.choice(cfg['genres'])
    history = load(HISTORY, [])
    used = [h.get('title', '') for h in history][-30:]
    recent = [h['format'] for h in history if h.get('format')][-8:]
    gemini = cfg.get('image_mode') == 'gemini_paid'
    brief = make_brief(genre, used, recent)
    story = ask(
        'Write a Hindi short video script for Instagram Reels and YouTube Shorts. Area: %s.\n'
        'Do not repeat or closely resemble these: %s.\n%s\n%s\n'
        'TOPIC BRIEF: %s\n'
        'You decide the structure, opening, order, tone and ending. Let this subject shape them; no template.\n'
        'Length: what the idea needs, about 30 seconds (8 to 11 lines), 45 seconds (12 to 16) or 60 seconds (17 to 22).%s\n'
        'Return JSON with: title, description (ending with a line of hashtags), mood (%s), format (a short name for your approach), '
        'hook (short opening line), %s, lines (narration lines of 5 to 12 words, Devanagari only), '
        'characters (object: id -> one English sentence, at most 250 characters, fixing the look of each recurring person, animal or '
        'thing; people have Indian looks unless the topic needs others; at most 3; empty object if none).'
        % (genre, '; '.join(used) or 'none yet', rules(), examples(),
           json.dumps(brief, ensure_ascii=False) if brief else 'none, choose a fresh specific topic yourself',
           ' Use exactly 9 or 18 lines.' if gemini else '', '/'.join(MOODS), VOICE_BRIEF),
        check_story(gemini), 4500)
    story = review(story, gemini)
    total = len(story['lines'])
    looks = story['characters']
    images = []
    for start in range(0, total, CHUNK):
        part = story['lines'][start:start + CHUNK]
        numbered = '\n'.join('%d. %s' % (i + 1, x) for i, x in enumerate(part))
        draft = ask(
            'Topic: %s\nFull script: %s\nCharacters: %s\nPlan one square picture for each of these %d narration lines:\n%s\n'
            '%s\nReturn JSON {"shots": [...]} in the same order. Each shot: means, who, framing, action, setting, light, mood.'
            % (story['title'], ' '.join(story['lines']), json.dumps(looks, ensure_ascii=False), len(part), numbered, PICTURE_RULES),
            check_shots_raw(len(part)), 2500)
        try:
            images += ask(
                'You check picture plans for an image model that draws every word literally.\nTopic: %s\nNarration lines:\n%s\n'
                'Plans:\n%s\n%s\nFor each shot, ask: would a viewer with the sound off understand this line? Does any word name a '
                'thing that is only a comparison? Rewrite the wrong ones, keep the right ones.\n'
                'Return JSON {"shots": [...]} with the same %d shots and keys.'
                % (story['title'], numbered, json.dumps(draft, ensure_ascii=False), PICTURE_RULES, len(part)),
                check_shots(len(part), looks, cfg['art_style']), 2500)
        except SystemExit as ex:
            print('[auto] picture check skipped |', str(ex)[:200], flush=True)
            images += check_shots(len(part), looks, cfg['art_style'])({'shots': draft})
    mood = str(story.get('mood') or '').lower()
    pkg = {'format': str(story.get('format') or '').split(':')[0], 'title': story['title'], 'description': story['description'], 'hook': story['hook'],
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
    pkg = load(path, {})
    hist.append({'title': pkg.get('title', ''), 'format': pkg.get('format', ''), 'at': time.strftime('%Y-%m-%d')})
    with open(HISTORY, 'w', encoding='utf-8') as fh:
        json.dump(hist[-200:], fh, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out')
    ap.add_argument('--record')
    a = ap.parse_args()
    record(a.record) if a.record else generate(a.out)
