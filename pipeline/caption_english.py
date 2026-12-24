#!/usr/bin/env python3
"""English words in English spelling in the captions. The narration stays pure Devanagari (voice and word timing are unchanged);
only the text drawn on screen changes. Used by Auto Reels only.

  python pipeline/caption_english.py /tmp/package.json   ask a free model for the English words, save them in the package
  install(rh)                                            (run_hindi.py) does nothing unless CAPTION_ENGLISH_FILE is set
"""
import json
import os
import re
import sys

EDGE = '.,!?;:\u0964\u0965"\'\u201c\u201d\u2018\u2019()[]\u2026\u2013\u2014-'


def swap(word, table):
    """The caption text for one spoken word, punctuation kept."""
    core = word.strip(EDGE)
    if core and core in table:
        return word.replace(core, table[core], 1)
    return word


def add(path):
    """Add package['caption_english'] = {Devanagari word: English spelling}. Never fails the run."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import auto_generate as ag
        with open(path, encoding='utf-8') as fh:
            pkg = json.load(fh)
        words = []
        for scene in pkg['scenes']:
            for w in scene['narration'].split():
                core = w.strip(EDGE)
                if core and core not in words:
                    words.append(core)

        def check(d):
            got = d.get('words')
            if not isinstance(got, dict):
                raise ValueError('words must be an object')
            return {k: str(v).strip() for k, v in got.items()
                    if k in words and re.match(r"^[A-Za-z][A-Za-z' -]*$", str(v).strip())}

        table = ag.ask(
            'These words come from a Hindi script written fully in Devanagari. Some are English words written in Devanagari '
            '(for example \u0938\u093e\u0907\u0902\u0938 = science, \u092a\u094d\u0932\u0948\u0928\u0947\u091f = planet).\nWords: %s\n'
            'Return JSON {"words": {word exactly as given: correct English spelling}} with every English word in the list, '
            'plural forms included. Leave out all Hindi and Urdu words and Indian names.'
            % json.dumps(words, ensure_ascii=False), check, 2000)
        pkg['caption_english'] = table
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(pkg, fh, ensure_ascii=False)
        print('[caption_english] English words:', ', '.join(table.values()) or 'none', flush=True)
    except (Exception, SystemExit) as ex:  # noqa
        print('::warning::English caption words not made, captions stay in Devanagari: ' + str(ex)[:200], flush=True)


def install(rh):
    path = os.environ.get('CAPTION_ENGLISH_FILE', '').strip()
    if not path:
        return
    with open(path, encoding='utf-8') as fh:
        table = json.load(fh).get('caption_english') or {}
    if not table:
        return
    hov = rh.hov
    orig_init = hov.CaptionTrack.__init__

    def caption_init(self, words):
        orig_init(self, [(swap(w[0], table),) + tuple(w[1:]) for w in words])

    hov.CaptionTrack.__init__ = caption_init
    print('[caption_english] ' + str(len(table)) + ' words will show in English', flush=True)


if __name__ == '__main__':
    add(sys.argv[1])
