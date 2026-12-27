#!/usr/bin/env python3
"""Text stage of the story reels: the same stages, models and checks as the auto reels (auto_reels_text.py and
auto_reels_writer.py), but for original fiction (love, thriller, crime, horror) with its own genres, rules, examples and history.

  python pipeline/story_reels_text.py --out /tmp/package.json
  python pipeline/story_reels_text.py --record /tmp/package.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import auto_generate as ag  # noqa: E402
import auto_reels_text as base  # noqa: E402
import auto_reels_writer as writer  # noqa: E402

ag.CONFIG = os.path.join(ROOT, 'jobs', 'story_genres.json')
ag.HISTORY = os.path.join(ROOT, 'state', 'story_history.json')
ag.RULES = os.path.join(ROOT, 'jobs', 'story_script_rules.md')
ag.PICTURES = os.path.join(ROOT, 'jobs', 'story_picture_rules.md')
ag.EXAMPLES = [os.path.join(ROOT, 'jobs', 'story_script_examples.md')]


def _dump(value):
    return json.dumps(value, ensure_ascii=False)


def make_brief(genre, used, recent):
    try:
        return ag.ask(
            'You plan short original fiction stories for vertical videos. Genre: ' + genre + '.\n'
            'Do not repeat or closely resemble these titles: ' + ('; '.join(used) or 'none yet') + '.\n'
            'Think of at least six different premises. Throw away any whose ending a viewer could guess from the start, and keep '
            'the one with the strongest opening moment, a clear thing to lose and a twist that a small early detail sets up. It '
            'must be possible to SHOW it in pictures. Ways of telling used recently, so choose something different: '
            + ('; '.join(recent) or 'none yet') + '.\n'
            'Return JSON with: topic (the premise), question (what the viewer will wonder), why_watch, facts (4 to 7 story beats '
            'in order: the opening moment, who and what they want, what goes wrong, the planted clue, the middle turn and the '
            'ending), surprise (the twist), payoff (what the viewer feels at the end), approach (a short name, then how the '
            'telling opens, moves and ends).',
            ag.check_brief, writer.BRIEF_ROOM)
    except SystemExit as ex:
        print('[story] brief skipped |', str(ex)[:200], flush=True)
        return None


def check_facts(brief):
    """A second model, on the next key, looks for plot holes while the writer works."""
    writer.LANE.n, writer.LANE.shift = 1, 1
    beats = [b for b in list(brief['facts']) + [brief.get('surprise')] if b]
    try:
        return ag.ask(
            'You check facts and story logic for a short fiction video. The story is invented: look only for plot holes, '
            'contradictions, a twist that the earlier beats do not set up, and wrong real-world details.\n'
            'PREMISE: ' + str(brief['topic']) + '\nBEATS: ' + _dump(beats) + '\n'
            'Return JSON {"doubts": [{"fact": "the beat as given", "problem": "what does not hold and how to fix it"}]}, '
            'with an empty list if it all holds.',
            writer.check_doubts, writer.FACT_ROOM)
    except SystemExit as ex:
        print('[story] logic check skipped |', str(ex)[:200], flush=True)
        return []


def write_script(genre, used, recent, brief, gemini):
    return ag.ask(
        'Write a Hindi short video script for Instagram Reels and YouTube Shorts that tells one complete original fiction story. '
        'Genre: ' + genre + '.\n'
        'Do not repeat or closely resemble these: ' + ('; '.join(used) or 'none yet') + '.\n'
        'Ways of telling used recently, choose something different: ' + ('; '.join(recent) or 'none yet') + '.\n'
        + ag.rules() + '\n' + ag.examples() + '\n'
        'STORY BRIEF: ' + (_dump(brief) if brief else 'none, invent a fresh premise yourself') + '\n'
        'Work in this order before answering: think of several opening lines and keep the one that stops the scroll; write the '
        'story as a chain of events that can be SHOWN, joined by "but" or "so"; plant the clue for the twist early as an '
        'ordinary detail; find the line where a viewer would swipe away and make something happen there; end on a short punch; '
        'then rewrite every weak, repeated or bookish line.\n'
        'Length: about 45 seconds (12 to 16 lines) or 60 seconds (17 to 22).'
        + (' Use exactly 9 or 18 lines.' if gemini else '') + '\n'
        'Return JSON with: title, description (ending with a line of hashtags), mood (' + '/'.join(ag.MOODS) + '), format (a short '
        'name for your approach), hook (short opening line, worded differently from line 1), voice_style (English, 50 to 80 '
        'words, written for this exact story: how a male narrator opens, where he slows or drops to a whisper, how the twist and '
        'the last line land), lines (narration lines of 5 to 12 words, Hindi words in Devanagari, English words in Latin '
        'letters), characters (object: id -> one English sentence, at most 250 characters, fixing the look of each recurring '
        'person or thing: ' + writer.LOOKS_RULE + '; people are clearly Indian (say Indian man or woman, skin, hair and clothes) '
        'unless the story needs others; at most 3; empty object if none).',
        ag.check_story(gemini), writer.SCRIPT_ROOM)


def judge(drafts):
    shown = '\n'.join('DRAFT ' + str(i + 1) + ': ' + _dump({k: d.get(k) for k in ('title', 'hook', 'lines')})
                      for i, d in enumerate(drafts))
    return ag.ask(
        'You judge Hindi short video scripts that each tell a short fiction story.\n' + ag.rules() + '\n' + shown + '\n'
        'Score each draft from 1 to 10: would a viewer stay after line 1 and again after line 4, is it clear who wants what and '
        'what is at risk, does something new happen every two or three lines, is the twist set up by an early detail yet hard to '
        'guess, is the last line a short punch with nothing after it, can each line be shown in one picture, is it free of '
        'filler, bookish words and worn-out endings?\n'
        'Return JSON {"scores": [' + str(len(drafts)) + ' numbers, one per draft in order], "problems": [{"draft": draft number, '
        '"problem": "the line and what is wrong with it"}]}',
        writer.check_verdict(len(drafts)), writer.JUDGE_ROOM)


def edit_script(story, brief, gemini, writer_model='', doubts=()):
    draft = {k: story.get(k) for k in ('title', 'description', 'mood', 'format', 'hook', 'voice_style', 'lines', 'characters')}
    doubted = ('Reviewers found these problems; fix each one: ' + _dump(list(doubts)) + '\n') if doubts else ''
    try:
        better = ag.ask(
            'You are a strict editor of a Hindi story channel.\n' + ag.rules() + '\n'
            'Story brief: ' + (_dump(brief) if brief else 'none given') + '\n' + doubted + 'Draft:\n' + _dump(draft) + '\n'
            'Judge it: would a viewer stay after line 1 and again after line 4, is the risk clear, does each line follow from the '
            'one before and raise the tension, is the twist set up by an early detail yet hard to guess, does it end on a short '
            'punch, can each line be shown in one picture, is any word filler, repeated or bookish? Then return the improved '
            'script: rewrite every line that fails and make the voice_style specific to this story (50 to 80 English words, for a '
            'male narrator). Keep the idea and the approach the writer chose. Keep what is already strong.\n'
            'Return JSON with the same keys. The description ends with its line of hashtags. In characters give '
            + writer.LOOKS_RULE + '. In lines and hook write Hindi words in Devanagari and English words in Latin letters, '
            + ('exactly 9 or 18 lines.' if gemini else '8 to 22 lines.'),
            ag.check_story(gemini), writer.SCRIPT_ROOM,
            avoid=None if 'gpt-oss-120b' in writer_model else writer_model or None)
        better['format'] = better.get('format') or story.get('format')
        tags = [w for w in str(story.get('description')).split() if w.startswith('#')]
        if tags and '#' not in str(better['description']):
            better['description'] = str(better['description']).rstrip() + '\n\n' + ' '.join(tags)
        return better
    except SystemExit as ex:
        print('[story] review skipped, keeping the draft |', str(ex)[:200], flush=True)
        return story


writer.make_brief = make_brief
writer.check_facts = check_facts
writer.write_script = write_script
writer.judge = judge
writer.edit_script = edit_script


def main():
    if '--record' in sys.argv:
        ag.record(sys.argv[sys.argv.index('--record') + 1])
    else:
        base.main()


if __name__ == '__main__':
    main()
