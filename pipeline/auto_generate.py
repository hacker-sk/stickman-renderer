#!/usr/bin/env python3
"""Auto reels: a free LLM (Groq -> NVIDIA -> OpenRouter) picks a topic from jobs/auto_genres.json and writes a
normal shorts package (see pipeline/package.py). Used by .github/workflows/auto_reels.yml; pipeline/code_reel.py reuses its model calls.

Stages: topic brief -> script -> editor review -> picture plan -> picture check.

  python pipeline/auto_generate.py --out /tmp/package.json      make a package
  python pipeline/auto_generate.py --record /tmp/package.json   remember its title so it is not repeated
"""
import argparse
import json
import os
import random
import re
import sys
import time

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
CONFIG = os.path.join(ROOT, 'jobs', 'auto_genres.json')
RULES = os.path.join(ROOT, 'jobs', 'auto_script_rules.md')
PICTURES = os.path.join(ROOT, 'jobs', 'auto_picture_rules.md')
EXAMPLES = [os.path.join(ROOT, 'jobs', n) for n in ('auto_script_examples.md', 'auto_script_examples_2.md')]
HISTORY = os.path.join(ROOT, 'state', 'auto_history.json')
MOODS = ('motivational', 'emotional', 'neutral')
CHUNK = 4   # scenes per image-prompt call: small requests fail less and fit small limits
DEAD = set()   # (key, model) pairs that are unusable for the rest of this run
COOL = {}   # (key, model) -> time until which it is not called (rate limit or a passing server error)
LAST = {'model': ''}   # model that gave the latest accepted answer
NVIDIA_MODELS = ('moonshotai/kimi-k3.1-pro', 'minimaxai/minimax-m3.1-flash', 'z-ai/glm-5.3-flash',
                 'nvidia/nemotron-3.5-super-vl-120b-a12b', 'stepfun-ai/step-5-preview',
                 'nvidia/nemotron-3.5-lightning-30b-a3b', 'nvidia/nemotron-3-ultra-550b-a55b')
IDLE_LIMIT = 75    # seconds with no data at all before giving up on a model
TOTAL_LIMIT = 420  # seconds for one whole answer
MAX_WAIT = 300     # most seconds one request may sleep, only when every provider is cooling down
GROQ_TRIES = 6     # failed tries one request allows Groq; other providers get 2
DAILY = re.compile(r'per[ _-]?day|daily|\b[RT]PD\b|insufficient|credits', re.I)   # a limit that will not clear during this run


class CutOff(ValueError):
    """The reply stopped before its JSON was complete, so the next try gets more answer room."""


def _end_of(text, start):
    """Index just after the brace that closes text[start], or -1 when the reply stops first."""
    depth = 0
    for m in re.compile(r'"(?:\\.|[^"\\])*"|[{}"]', re.S).finditer(text, start):
        t = m.group()
        if t == '"':
            return -1   # a string that never ends
        if t == '{':
            depth += 1
        elif t == '}':
            depth -= 1
            if not depth:
                return m.end()
    return -1


def _loads(raw):
    try:
        return json.loads(raw, strict=False)   # strict=False: line breaks inside strings are fine
    except ValueError:   # trailing commas and stray backslashes, common slips of small models
        fixed = re.sub(r'("(?:\\.|[^"\\])*")|,(?=\s*[}\]])', lambda m: m.group(1) or '', raw)
        fixed = re.sub(r"""(\\["\\/bfnrt]|\\u[0-9a-fA-F]{4})|\\('?)""", lambda m: m.group(1) or m.group(2) or '\\\\', fixed)
        return json.loads(fixed, strict=False)


def read_json(text, stopped=''):
    """The JSON object in a model's reply, taken out of thinking, code fences and surrounding words. If there is none,
    the ValueError says in plain words what is wrong, for the log and for the retry."""
    text = (text or '').split('</think>')[-1].strip()
    long = stopped == 'length'
    if text.startswith('<think>'):
        raise CutOff('the model only thought and gave no answer')
    if not text:
        if stopped.startswith('error'):
            raise ValueError('the server sent no answer (%s)' % stopped)
        if long:
            raise CutOff('the reply was empty: all the answer room went on thinking')
        raise ValueError('the reply was empty')
    best, size, broken, cut = None, 0, '', 0
    pos = text.find('{')
    while pos >= 0:
        end = _end_of(text, pos)
        if end < 0:
            cut = len(text) - pos
            break
        try:
            found = _loads(text[pos:end])
            if end - pos > size:
                best, size = found, end - pos
        except json.JSONDecodeError as ex:
            broken = broken or 'the JSON is broken (%s) near: %s' % (ex.msg, ex.doc[max(0, ex.pos - 30):ex.pos + 30])
        pos = text.find('{', end)
    if best is not None and cut <= size:
        return best
    if cut or long:
        raise CutOff('the JSON is not complete: cut off, or a quote or brace is missing')
    raise ValueError(broken or 'the reply has no JSON object, it begins: ' + text[:60])


def complete(url, key, body):
    """Streamed chat call (a slow but working model does not time out). Returns (response, text)."""
    r = requests.post(url, headers={'Authorization': 'Bearer ' + key}, json=dict(body, stream=True), timeout=IDLE_LIMIT, stream=True)
    if r.status_code >= 400:
        return r, ''
    r.stopped = ''   # why the answer ended: the finish reason, or the server's error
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
        try:
            chunk = json.loads(data)
        except ValueError:
            continue
        if chunk.get('error'):
            r.stopped = 'error: %s' % str(chunk['error'])[:150]
        for c in chunk.get('choices') or []:
            parts.append((c.get('delta') or {}).get('content') or '')
            r.stopped = c.get('finish_reason') or r.stopped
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


def bench(key=None, model=None, seconds=None):
    """Set aside every provider matching key and/or model: for the rest of the run, or for some seconds."""
    for _, _, k, m in providers():
        if (key is None or k == key) and (model is None or m == model):
            if seconds is None:
                DEAD.add((k, m))
            else:
                COOL[(k, m)] = max(COOL.get((k, m), 0), time.time() + seconds)


def ask(prompt, check, size, avoid=None):
    """Return check(parsed JSON) from the first provider that gives a usable answer. size = answer token limit.
    avoid = a model to skip, so that a review comes from a different model than the draft.
    A limited, silent or failing provider is set aside and the next one is used at once. The run only sleeps when
    every usable provider is cooling down."""
    errors, notes, fails, limits, waited, roomier = [], {}, {}, {}, 0.0, set()
    while True:
        now = time.time()
        alive = [p for p in providers() if (p[2], p[3]) not in DEAD and p[3] != avoid
                 and fails.get((p[2], p[3]), 0) < (GROQ_TRIES if p[0].startswith('groq') else 2) and limits.get((p[2], p[3]), 0) < 6]
        if not alive:
            break
        ready = [p for p in alive if COOL.get((p[2], p[3]), 0) <= now]
        if not ready:
            wait = min(COOL[(p[2], p[3])] for p in alive) - now + 1
            if waited + wait > MAX_WAIT:
                errors.append('every provider is rate limited')
                break
            print('[auto] all providers cooling down, waiting %d seconds' % wait, flush=True)
            time.sleep(wait)
            waited += wait
            continue
        name, url, key, model = ready[0]
        pair = (key, model)
        groq, nvidia = name.startswith('groq'), name.startswith('nvidia')
        note = notes.get(pair, '')
        # reasoning models spend answer tokens on thinking, so NVIDIA gets double room; Groq is kept small for its per-minute limit
        body = {'model': model, 'temperature': 0.8, 'max_tokens': size * 2 if nvidia else size,
                'messages': [{'role': 'system', 'content': 'Reply with one JSON object only.'},
                             {'role': 'user', 'content': prompt + note}]}
        if groq:
            # Groq counts prompt + answer room against 8000 tokens a minute, so a long prompt leaves less room
            body['max_tokens'] = min(size, max(2500, 7800 - len(prompt + note) // 3))
        elif pair in roomier:
            body['max_tokens'] = body['max_tokens'] * 3 // 2
        if groq and 'gpt-oss' in model:
            body['reasoning_effort'] = 'medium' if size >= 3500 else 'low'   # more thought for scripts
        try:
            r, text = complete(url, key, body)
            if r.status_code == 429:
                limits[pair] = limits.get(pair, 0) + 1
                try:
                    wait = float(r.headers.get('retry-after') or 60)
                except ValueError:
                    wait = 60.0
                if DAILY.search(r.text) or wait > 900:
                    errors.append(name + ' ' + model + ': daily quota used up, not used again in this run')
                    bench(key, None if name == 'openrouter' else model)
                else:
                    errors.append(name + ' ' + model + ': rate limit, set aside for %d seconds' % wait)
                    bench(key, None if nvidia else model, max(wait, 5) + 2)   # NVIDIA limits the whole key
            elif r.status_code >= 400:
                errors.append('%s %s: HTTP %s %s' % (name, model, r.status_code, r.text[:150]))
                if r.status_code in (401, 402):
                    bench(key)   # bad key or no credit left
                elif r.status_code in (404, 410):
                    bench(None, model)
                elif r.status_code == 403:
                    bench(key, model)
                elif r.status_code >= 500 and groq:
                    fails[pair] = fails.get(pair, 0) + 1
                    bench(key, model, 20)
                else:
                    fails[pair] = 99   # this request does not work here
                    if r.status_code >= 500:
                        bench(key, model, 120)
            else:
                data = read_json(text, getattr(r, 'stopped', ''))
                try:
                    result = check(data)
                except ValueError:
                    raise
                except Exception as ex:
                    raise ValueError('the JSON does not have the asked shape (%s: %s)' % (type(ex).__name__, ex))
                print('[auto] answer from', name, model, flush=True)
                LAST['model'] = model
                return result
        except requests.RequestException as ex:
            errors.append(name + ' ' + model + ': no reply: ' + str(ex)[:150])
            if groq:
                fails[pair] = fails.get(pair, 0) + 1
                bench(key, model, 20)
            else:
                bench(None, model)   # it is slow for every key, so skip it on all of them
        except Exception as ex:  # noqa
            errors.append(name + ' ' + model + ': ' + str(ex)[:150])
            fails[pair] = fails.get(pair, 0) + 1
            notes[pair] = '\nYour last answer was rejected: ' + str(ex)[:200] + '. Fix it.'
            if isinstance(ex, CutOff):
                roomier.add(pair)
                notes[pair] += ' Think briefly and keep the answer short.'
        print('[auto]', errors[-1][:250], flush=True)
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


def picture_rules():
    with open(PICTURES, encoding='utf-8') as fh:
        return fh.read()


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
    parts = []
    for path in EXAMPLES:
        try:
            with open(path, encoding='utf-8') as fh:
                parts += ['## ' + p.strip() for p in fh.read().split('\n## ')[1:]]
        except OSError:
            pass
    if not parts:
        return ''
    return ('EXAMPLES of good storytelling. Learn their clarity and variety; do not copy their topic, opening, structure or ending. '
            'The rules above win on language: write English words in Latin letters even where an example uses Devanagari for them.\n'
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
            'Return JSON with the same keys. In lines and hook write Hindi words in Devanagari and English words in Latin letters, %s.'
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
        'hook (short opening line), %s, lines (narration lines of 5 to 12 words, Hindi words in Devanagari, English words in Latin letters), '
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
            '%s\nReturn JSON {"shots": [...]} in the same order. Each shot: means (the idea of the line in one sentence), who, '
            'framing, action (the main subject and its arrangement), setting, light (with colour palette), mood.'
            % (story['title'], ' '.join(story['lines']), json.dumps(looks, ensure_ascii=False), len(part), numbered, picture_rules()),
            check_shots_raw(len(part)), 2500)
        try:
            images += ask(
                'You check picture plans for a small image model that draws every word literally.\nTopic: %s\nNarration lines:\n%s\n'
                'Plans:\n%s\n%s\nRewrite any shot that is too complex to render, unrelated to its idea, scientifically wrong, worded as '
                'a figure of speech, or too similar to its neighbour. Keep the good ones.\n'
                'Return JSON {"shots": [...]} with the same %d shots and keys.'
                % (story['title'], numbered, json.dumps(draft, ensure_ascii=False), picture_rules(), len(part)),
                check_shots(len(part), looks, cfg['art_style']), 2500)
        except SystemExit as ex:
            print('[auto] picture check skipped |', str(ex)[:200], flush=True)
            images += check_shots(len(part), looks, cfg['art_style'])({'shots': draft})
    mood = str(story.get('mood') or '').lower()
    pkg = {'format': str(story.get('format') or '').split(':')[0], 'title': story['title'], 'description': story['description'], 'hook': story['hook'],
           'mood': mood if mood in MOODS else 'emotional', 'voice_style': story['voice_style'],
           'art_style': 'auto reel', 'bgm': False, 'image_mode': cfg.get('image_mode') or 'cloudflare', 'allow_latin': True,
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
