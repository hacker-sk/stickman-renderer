#!/usr/bin/env python3
"""Script and pictures of the auto reels, written the way the code video reels write theirs, fitted to an image model:
topic brief -> script -> critic -> one visual plan for the whole reel -> picture prompts in batches that follow the
plan -> picture check. A step that only improves (brief, critic, visual plan, picture check) is skipped when no model
can do it. Model calls are auto_generate.ask; the code reels do not use this file.
"""
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_generate as ag  # noqa: E402

# answer room in tokens: NVIDIA gets double (auto_generate.ask), Groq is cut to its per-minute limit
BRIEF_ROOM, SCRIPT_ROOM, PLAN_ROOM, SHOT_ROOM = 3000, 8000, 6000, 3400
SHOTS = ('wide', 'close-up', 'top view', 'low angle', 'symmetrical', 'off-centre', 'cut-away', 'scale contrast')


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
        'fixing the look of each recurring person, animal or thing; people have Indian looks unless the topic needs others; at '
        'most 3; empty object if none).'
        % (genre, '; '.join(used) or 'none yet', '; '.join(recent) or 'none yet', ag.rules(), ag.examples(),
           json.dumps(brief, ensure_ascii=False) if brief else 'none, choose a fresh specific topic yourself',
           ' Use exactly 9 or 18 lines.' if gemini else '', '/'.join(ag.MOODS), ag.VOICE_BRIEF),
        ag.check_story(gemini), SCRIPT_ROOM)


def edit_script(story, brief, gemini):
    """The critic. gpt-oss-120b may judge its own draft; other models are judged by a different one."""
    draft = {k: story.get(k) for k in ('title', 'description', 'mood', 'format', 'hook', 'voice_style', 'lines', 'characters')}
    facts = {k: brief.get(k) for k in ('facts', 'surprise', 'payoff')} if brief else 'none given'
    try:
        better = ag.ask(
            'You are a strict editor of a Hindi science and entertainment channel.\n%s\nThe writer\'s notes, to be checked too: '
            '%s\nDraft:\n%s\n'
            'Judge it: does line 1 stop the scroll, is every fact true, does each line follow from the one before, is there a '
            'surprise and a clear payoff, can each line be shown in one picture, is any word filler, repeated or bookish? Then '
            'return the improved script: rewrite every line that fails, correct or cut anything unsure, give a line that says '
            'nothing new a concrete detail, and make the voice_style specific to this script (50 to 80 English words). Keep the '
            'idea and the approach the writer chose: do not push it into a standard structure. Keep what is already strong.\n'
            'Return JSON with the same keys. In lines and hook write Hindi words in Devanagari and English words in Latin '
            'letters, %s.'
            % (ag.rules(), json.dumps(facts, ensure_ascii=False), json.dumps(draft, ensure_ascii=False),
               'exactly 9 or 18 lines' if gemini else '8 to 22 lines'),
            ag.check_story(gemini), SCRIPT_ROOM, avoid=None if 'gpt-oss-120b' in ag.LAST['model'] else ag.LAST['model'])
        better['format'] = better.get('format') or story.get('format')
        return better
    except SystemExit as ex:
        print('[auto] review skipped, keeping the draft |', str(ex)[:200], flush=True)
        return story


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
    lines, looks = story['lines'], story['characters']
    images = []
    for start in range(0, len(lines), ag.CHUNK):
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
            images += ag.ask(
                'You check picture plans for a small image model that draws every word literally.\nTopic: %s\n%sNarration '
                'lines:\n%s\nPlans:\n%s\n%s\nRewrite any shot that is too complex to render, unrelated to its idea, '
                'scientifically wrong, worded as a figure of speech, too similar to its neighbour or off the visual plan. Keep '
                'the good ones.\nReturn JSON {"shots": [...]} with the same %d shots and keys.'
                % (story['title'], guide(plan), numbered, json.dumps(draft, ensure_ascii=False), ag.picture_rules(), len(part)),
                ag.check_shots(len(part), looks, style), SHOT_ROOM)
        except SystemExit as ex:
            print('[auto] picture check skipped |', str(ex)[:200], flush=True)
            images += ag.check_shots(len(part), looks, style)({'shots': draft})
    return images


def generate(out_path):
    cfg = ag.load(ag.CONFIG, {})
    ag.show_models()
    genre = random.choice(cfg['genres'])
    history = ag.load(ag.HISTORY, [])
    used = [h.get('title', '') for h in history][-30:]
    recent = [h['format'] for h in history if h.get('format')][-8:]
    gemini = cfg.get('image_mode') == 'gemini_paid'
    brief = make_brief(genre, used, recent)
    story = edit_script(write_script(genre, used, recent, brief, gemini), brief, gemini)
    images = pictures(story, visual_plan(story), cfg['art_style'])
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
