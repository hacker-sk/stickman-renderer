#!/usr/bin/env python3
"""Script and pictures of the auto reels, written the way the code video reels write theirs, fitted to an image model:
topic brief -> one script draft per NVIDIA key (while a second model checks the brief's facts) -> one judge per key, the
best draft wins -> critic -> one visual plan for the whole reel -> picture prompts in batches that follow the plan, one
batch per key at the same time -> picture check. The topic brief and the visual plan go to two keys and the first good
answer is used. A step that only improves (brief, fact check, judges, critic, visual plan, picture check) is skipped
when no model can do it. Model
calls are auto_generate.ask; the code reels do not use this file.
"""
import itertools
import json
import os
import queue
import random
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_generate as ag  # noqa: E402
import code_reel_nvidia as nv  # noqa: E402

# answer room in tokens: NVIDIA gets double (auto_generate.ask), Groq is cut to its per-minute limit
BRIEF_ROOM, SCRIPT_ROOM, PLAN_ROOM, SHOT_ROOM, FACT_ROOM = 3000, 8000, 6000, 3400, 3000
JUDGE_ROOM = 5000
GRACE = 90   # seconds the third key gets after two scripts or verdicts are in
SHOTS = ('wide', 'close-up', 'top view', 'low angle', 'symmetrical', 'off-centre', 'cut-away', 'scale contrast')
# per thread: n = the NVIDIA key it starts with, shift = the model it starts with (read by auto_reels_text.install)
LANE = threading.local()
LOOKS_RULE = 'only how it looks (shape, colours, clothes, size), never a place, a camera view or an order of shots'


def key_count():
    return max(1, len(nv.keys()))


def together(jobs, grace=None):
    """Runs the jobs at the same time, job n starting on key n and model n. Returns (answer, model) of those that succeed,
    in job order. After two successes (one when grace is 0) the rest get `grace` seconds, then they are left behind."""
    got = queue.Queue()

    def run(n, job):
        LANE.n = LANE.shift = n
        try:
            got.put((n, job(), getattr(LANE, 'model', '')))
        except BaseException as ex:  # noqa: SystemExit is how auto_generate.ask fails
            print('[auto] one attempt failed |', str(ex)[:200], flush=True)
            got.put((n, None, ''))

    for n, job in enumerate(jobs):
        threading.Thread(target=run, args=(n, job), daemon=True).start()
    done, until = [], None
    need = 1 if grace == 0 else min(2, len(jobs))
    for _ in jobs:
        try:
            answer = got.get(timeout=None if until is None else max(0, until - time.time()))
        except queue.Empty:
            break
        if answer[1] is not None:
            done.append(answer)
            if until is None and len(done) >= need:
                until = time.time() + (GRACE if grace is None else grace)
    return [(result, model) for _, result, model in sorted(done, key=lambda a: a[0])]


def first(job):
    """The same request on two keys and models, the first good answer is used: one slow model does not stall the run."""
    done = together([job] * min(2, key_count()), grace=0)
    return done[0][0] if done else None


def make_brief(genre, used, recent):
    try:
        return ag.ask(
            'You plan short educational and entertainment videos. Area: %s.\nDo not repeat or closely resemble these titles: %s.\n'
            'Think of at least six specific topics in this area and keep the one that would stop a viewer from scrolling and that '
            'can be SHOWN in pictures. Then decide how this particular subject is best told. There is no list of formats and no '
            'required structure: the approach must come from the subject itself, and you may invent one. Approaches used recently, '
            'so choose something different: %s.\n'
            'Return JSON with: topic, question (what the viewer will wonder), why_watch, facts (4 to 7 well established facts, '
            'each concrete: a name, number, size, place or comparison; leave out anything you are unsure of), surprise (the fact '
            'most viewers do not expect), payoff (what the viewer understands at the end), approach (a short name, then how the '
            'telling opens, moves and ends).' % (genre, '; '.join(used) or 'none yet', '; '.join(recent) or 'none yet'),
            ag.check_brief, BRIEF_ROOM)
    except SystemExit as ex:
        print('[auto] brief skipped |', str(ex)[:200], flush=True)
        return None


def check_doubts(d):
    got = d.get('doubts')
    if not isinstance(got, list):
        raise ValueError('doubts must be a list')
    return [x for x in got if isinstance(x, dict) and x.get('fact') and x.get('problem')][:6]


def check_facts(brief):
    """A second model, on the next key, reads the brief's facts while the writer works."""
    LANE.n, LANE.shift = 1, 1
    claims = list(brief['facts']) + [brief.get('surprise')]
    try:
        return ag.ask(
            'You check facts for a short video. Any of them may be wrong, above all where something happened or was found, '
            'whose name it is, what a person was or did, and every number.\nTOPIC: %s\nCLAIMS: %s\n'
            'Return JSON {"doubts": [{"fact": "the claim as given", "problem": "what is wrong or unsure, and the right version '
            'if you are sure of it"}]}, with an empty list if every claim holds.'
            % (brief['topic'], json.dumps([c for c in claims if c], ensure_ascii=False)),
            check_doubts, FACT_ROOM)
    except SystemExit as ex:
        print('[auto] fact check skipped |', str(ex)[:200], flush=True)
        return []


def write_script(genre, used, recent, brief, gemini):
    return ag.ask(
        'Write a Hindi short video script for Instagram Reels and YouTube Shorts. Area: %s.\n'
        'Do not repeat or closely resemble these: %s.\nApproaches used recently, choose something different: %s.\n%s\n%s\n'
        'TOPIC BRIEF: %s\n'
        'Work in this order before answering: think of several opening lines and keep the one that stops the scroll; check every '
        'fact and leave out anything unsure; write the script as a chain of cause and effect, where each line follows from the '
        'one before and adds one new concrete thing that can be SHOWN; then read your draft as a strict editor and rewrite every '
        'weak, repeated or bookish line. Put a surprise after the opening and a clear payoff at the end.\n'
        'You decide the structure, opening, order, tone and ending. Let this subject shape them; no template.\n'
        'Length: what the idea needs, about 30 seconds (8 to 11 lines), 45 seconds (12 to 16) or 60 seconds (17 to 22).%s\n'
        'Return JSON with: title, description (ending with a line of hashtags), mood (%s), format (a short name for your approach), '
        'hook (short opening line, worded differently from line 1), %s, lines (narration lines of 5 to 12 words, Hindi words in '
        'Devanagari, English words in Latin letters), characters (object: id -> one English sentence, at most 250 characters, '
        'fixing the look of each recurring person, animal or thing: %s; people have Indian looks unless the topic needs others; '
        'at most 3; empty object if none).'
        % (genre, '; '.join(used) or 'none yet', '; '.join(recent) or 'none yet', ag.rules(), ag.examples(),
           json.dumps(brief, ensure_ascii=False) if brief else 'none, choose a fresh specific topic yourself',
           ' Use exactly 9 or 18 lines.' if gemini else '', '/'.join(ag.MOODS), ag.VOICE_BRIEF, LOOKS_RULE),
        ag.check_story(gemini), SCRIPT_ROOM)


def check_verdict(count):
    def check(d):
        scores, problems = d.get('scores'), d.get('problems')
        if not isinstance(scores, list) or len(scores) != count:
            raise ValueError('scores must have exactly %d numbers' % count)
        if not isinstance(problems, list):
            raise ValueError('problems must be a list')
        return {'scores': [float(x) for x in scores], 'problems': [x for x in problems if isinstance(x, dict) and x.get('problem')]}
    return check


def judge(drafts):
    shown = '\n'.join('DRAFT %d: %s' % (i + 1, json.dumps({k: d.get(k) for k in ('title', 'hook', 'lines')}, ensure_ascii=False))
                      for i, d in enumerate(drafts))
    return ag.ask(
        'You judge Hindi short video scripts written for the same topic.\n%s\n%s\n'
        'Score each draft from 1 to 10: does line 1 stop the scroll, is every fact true, does each line follow from the one '
        'before, is there a surprise and a clear payoff, can each line be shown in one picture, is it free of filler and '
        'bookish words? Assume a fact may be wrong, above all where something happened, whose name it is, what a person was '
        'or did, and every number.\nReturn JSON {"scores": [%d numbers, one per draft in order], "problems": [{"draft": '
        'draft number, "problem": "the line or claim and what is wrong with it"}]}'
        % (ag.rules(), shown, len(drafts)), check_verdict(len(drafts)), JUDGE_ROOM)


def pick(drafts):
    """(index of the best draft, what the judges found wrong in it). The judges work at the same time."""
    if len(drafts) < 2:
        return 0, []
    verdicts = [v for v, _ in together([lambda: judge(drafts)] * key_count())]
    if not verdicts:
        print('[auto] judging skipped, keeping draft 1', flush=True)
        return 0, []
    totals = [sum(v['scores'][i] for v in verdicts) for i in range(len(drafts))]
    best = totals.index(max(totals))
    print('[auto] %d judge(s), average scores %s: draft %d chosen'
          % (len(verdicts), ', '.join('%.1f' % (t / len(verdicts)) for t in totals), best + 1), flush=True)
    found = [str(x['problem']) for v in verdicts for x in v['problems']
             if re.sub(r'\D', '', str(x.get('draft')).split('.')[0]) == str(best + 1)]
    return best, found[:10]


def edit_script(story, brief, gemini, writer_model='', doubts=()):
    """The critic. gpt-oss-120b may judge its own draft; other models are judged by a different one."""
    draft = {k: story.get(k) for k in ('title', 'description', 'mood', 'format', 'hook', 'voice_style', 'lines', 'characters')}
    facts = {k: brief.get(k) for k in ('facts', 'surprise', 'payoff')} if brief else 'none given'
    doubted = ('Reviewers found these problems; fix each one. Correct a fact only if you are sure of the right version, otherwise '
               'leave the claim out of the lines, title, hook, description and characters: %s\n'
               % json.dumps(list(doubts), ensure_ascii=False)) if doubts else ''
    try:
        better = ag.ask(
            'You are a strict editor of a Hindi science and entertainment channel.\n%s\nThe writer\'s notes, to be checked too: '
            '%s\n%sDraft:\n%s\n'
            'Judge it: does line 1 stop the scroll, is every fact true, does each line follow from the one before, is there a '
            'surprise and a clear payoff, can each line be shown in one picture, is any word filler, repeated or bookish? Then '
            'return the improved script: rewrite every line that fails, correct or cut anything unsure, give a line that says '
            'nothing new a concrete detail, and make the voice_style specific to this script (50 to 80 English words). Keep the '
            'idea and the approach the writer chose: do not push it into a standard structure. Keep what is already strong.\n'
            'Return JSON with the same keys. The description ends with its line of hashtags. In characters give %s. In lines and '
            'hook write Hindi words in Devanagari and English words in Latin letters, %s.'
            % (ag.rules(), json.dumps(facts, ensure_ascii=False), doubted, json.dumps(draft, ensure_ascii=False), LOOKS_RULE,
               'exactly 9 or 18 lines' if gemini else '8 to 22 lines'),
            ag.check_story(gemini), SCRIPT_ROOM,
            avoid=None if 'gpt-oss-120b' in writer_model else writer_model or None)
        better['format'] = better.get('format') or story.get('format')
        tags = [w for w in str(story.get('description')).split() if w.startswith('#')]
        if tags and '#' not in str(better['description']):
            better['description'] = str(better['description']).rstrip() + '\n\n' + ' '.join(tags)
        return better
    except SystemExit as ex:
        print('[auto] review skipped, keeping the draft |', str(ex)[:200], flush=True)
        return story


def plain_looks(looks):
    """A character's sentence goes into every picture of it, so camera words there make split pictures."""
    out = {}
    for name, text in looks.items():
        plain = re.sub(r',?\s*\b(?:shown|seen|viewed)\b[^,.;]*', '', str(text), flags=re.I).strip()
        out[name] = plain if len(plain.split()) > 1 else str(text)
    return out


def shot_type(value):
    plain = re.sub(r'[^a-z]', '', str(value or '').lower())
    return next((s for s in SHOTS if re.sub(r'[^a-z]', '', s) in plain), plain)


def check_plan(total):
    asked = []   # too little variety is sent back once; after that a usable plan is better than none

    def check(d):
        look, shots = str(d.get('look') or '').strip(), d.get('shots')
        if not look:
            raise ValueError('missing look')
        if not isinstance(shots, list) or len(shots) != total:
            raise ValueError('shots must have exactly %d items' % total)
        out = []
        for n, s in enumerate(shots, 1):
            if not isinstance(s, dict) or not all(str(s.get(k) or '').strip() for k in ('idea', 'subject', 'place')):
                raise ValueError('shot %d needs idea, shot, subject and place' % n)
            out.append({'shot': shot_type(s.get('shot')), 'subject': str(s['subject']).strip()[:140],
                        'place': str(s['place']).strip()[:100], 'idea': str(s['idea']).strip()[:140]})
        types = [s['shot'] for s in out]
        if not asked and (any(a == b for a, b in zip(types, types[1:])) or len(set(types)) < 3):
            asked.append(True)
            raise ValueError('use at least 3 shot types and never the same one twice in a row')
        return {'look': look[:400], 'shots': out}
    return check


def visual_plan(story):
    """One plan for all pictures, so that the batches that follow make one film and not separate sets."""
    lines = story['lines']
    try:
        return ag.ask(
            'You are the visual director of a Hindi short video. Before any picture is written in detail, plan the pictures of '
            'the whole reel.\nTopic: %s\nNarration, one picture per line:\n%s\nCharacters: %s\n%s\n'
            'Give the reel one visual thread: a palette, recurring places or objects, and a change of scale or viewpoint where it '
            'surprises. Each picture shows the idea of its line so that it is clear with the sound off, with the key object '
            'large. Use at least 3 shot types and never the same one twice in a row. Follow the picture rules above: one '
            'dominant subject, no text, no split screens.\n'
            'Return JSON {"look": "palette and visual thread in 1 or 2 sentences", "shots": [exactly %d of {"idea": "what the '
            'viewer must understand", "shot": "one of %s", "subject": "the one main thing and what it is doing", "place": '
            '"where"}]}'
            % (story['title'], '\n'.join('%d. %s' % (i + 1, x) for i, x in enumerate(lines)),
               json.dumps(story['characters'], ensure_ascii=False), ag.picture_rules(), len(lines), ', '.join(SHOTS)),
            check_plan(len(lines)), PLAN_ROOM)
    except SystemExit as ex:
        print('[auto] visual plan skipped |', str(ex)[:200], flush=True)
        return None


def guide(plan):
    if not plan:
        return ''
    rows = '\n'.join('%d. %s | %s | %s | %s' % (i + 1, s['shot'], s['subject'], s['place'], s['idea'])
                     for i, s in enumerate(plan['shots']))
    return ('VISUAL PLAN of the whole reel (line | shot | subject | place | idea):\n%s\nLook, kept in every picture: %s\n'
            'For each line follow its shot, subject and place, with the same palette and recurring objects as the rest.\n'
            % (rows, plan['look']))


def pictures(story, plan, style):
    """The batches do not depend on each other, so each NVIDIA key works on one at the same time."""
    lines, looks = story['lines'], story['characters']

    def batch(start):
        part = lines[start:start + ag.CHUNK]
        numbered = '\n'.join('%d. %s' % (start + i + 1, x) for i, x in enumerate(part))
        draft = ag.ask(
            'Topic: %s\nFull script: %s\nCharacters: %s\n%sPlan one square picture for each of these %d narration lines:\n%s\n'
            '%s\nReturn JSON {"shots": [...]} in the same order. Each shot: means (the idea of the line in one sentence), who, '
            'framing, action (the main subject and its arrangement), setting, light (with colour palette), mood.'
            % (story['title'], ' '.join(lines), json.dumps(looks, ensure_ascii=False), guide(plan), len(part), numbered,
               ag.picture_rules()),
            ag.check_shots_raw(len(part)), SHOT_ROOM)
        try:
            return ag.ask(
                'You check picture plans for a small image model that draws every word literally.\nTopic: %s\n%sNarration '
                'lines:\n%s\nPlans:\n%s\n%s\nRewrite any shot that is too complex to render, unrelated to its idea, '
                'scientifically wrong, worded as a figure of speech, too similar to its neighbour or off the visual plan. Keep '
                'the good ones.\nReturn JSON {"shots": [...]} with the same %d shots and keys.'
                % (story['title'], guide(plan), numbered, json.dumps(draft, ensure_ascii=False), ag.picture_rules(), len(part)),
                ag.check_shots(len(part), looks, style), SHOT_ROOM)
        except SystemExit as ex:
            print('[auto] picture check skipped |', str(ex)[:200], flush=True)
            return ag.check_shots(len(part), looks, style)({'shots': draft})

    lane = itertools.count()

    def pin():
        LANE.n = next(lane)

    with ThreadPoolExecutor(max_workers=max(1, len(nv.keys())), initializer=pin) as pool:
        done = list(pool.map(batch, range(0, len(lines), ag.CHUNK)))
    return [image for part in done for image in part]


def generate(out_path):
    cfg = ag.load(ag.CONFIG, {})
    ag.show_models()
    genre = random.choice(cfg['genres'])
    history = ag.load(ag.HISTORY, [])
    used = [h.get('title', '') for h in history][-30:]
    recent = [h['format'] for h in history if h.get('format')][-8:]
    gemini = cfg.get('image_mode') == 'gemini_paid'
    brief = first(lambda: make_brief(genre, used, recent))
    with ThreadPoolExecutor(max_workers=1) as side:
        checking = side.submit(check_facts, brief) if brief else None
        drafts = together([lambda: write_script(genre, used, recent, brief, gemini)] * key_count())
        if not drafts:
            raise SystemExit('No script draft could be written, see the failed attempts above')
        doubts = checking.result() if checking else []
    for d in doubts:
        print('[auto] fact doubted:', str(d['fact'])[:120], '|', str(d['problem'])[:160], flush=True)
    best, found = pick([d for d, _ in drafts])
    draft, writer_model = drafts[best]
    story = edit_script(draft, brief, gemini, writer_model, doubts + found)
    story['characters'] = plain_looks(story['characters'])
    plan = first(lambda: visual_plan(story))
    images = pictures(story, plan, cfg['art_style'])
    mood = str(story.get('mood') or '').lower()
    pkg = {'format': str(story.get('format') or '').split(':')[0], 'title': story['title'], 'description': story['description'],
           'hook': story['hook'], 'mood': mood if mood in ag.MOODS else 'emotional', 'voice_style': story['voice_style'],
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
