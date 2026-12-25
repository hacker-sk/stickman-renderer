"""Finished package written in Claude chat (the old n8n 'Claude Script Input' webhook, now the `package` workflow input).

The package carries everything the renderer needs, so no topic, script or image-prompt step runs, and the preset art styles
(pipeline/styles.py) are NOT used for a package:

{
  "title": "...", "description": "...", "mood": "emotional",          (mood: motivational|emotional|neutral; the older inspiring|mysterious|dramatic|upbeat|calm still work)
  "hashtags": ["..."], "tags": ["..."],                              (optional, same handling as the script step)
  "hook": "opening line shown above the picture"  or  {"line": "...", "focus": "..."},   (optional, default = script opening)
  "art_style": "short name of the look, e.g. Rich Pencil and Ink Watercolor Storybook",
                                                                     (optional, only a label passed to the renderer for its fallback image providers; default "illustration".
                                                                      It does not add any style wording: the style text is written in the style field)
  "voice_style": "delivery style for this script",                    (optional, written for every script; sent after the Iapetus voice description; default style when empty)
  "random_bg": true,                                                 (optional, default false = plain black screen; true = one random artwork background)
  "bgm": true,                                                       (optional, default false = no background music; true = a song picked by the mood)
  "image_defaults": {"style": "...", "negative": "..."},               (optional: fields every scene (and every reference sheet) gets unless it has its own value)
  "reference_sheets": {"guide": {fields}, "forest": {fields}},       (optional: one picture per recurring character, animal, object or place, made BEFORE the scenes)
  "scenes": [{"narration": "Hindi in Devanagari",
              "image": {"framing": "...", "characters": "...", "action": "...", "setting": "...", "light": "...", "mood": "...", "style": "...",
                        "refs": ["guide", "scene:8"], "ref_note": "Image 0 is ..., image 1 is ...", "negative": "..."}}, ...]
                                                                     (the older {"narration": "...", "image_prompt": "one English text"} still works)
}

STORY. No fixed story format and no fixed story rules: the story, its shape, its length and its tone are decided freshly for every
package, because nobody knows in advance what will work. Narration is Devanagari only ("allow_latin": true, set by Auto Reels, permits English words).

SCENES. Cut often: one scene per sentence or clause, a new picture about every 2 to 4 seconds (roughly 5 to 12 spoken words), so an
80 second story has 25 to 35 scenes. Never fewer than about 4 spoken words in a scene (the renderer holds a picture at least 0.8 s).
Long sentences are split at a comma or at a quote. Every picture shows exactly the beat spoken at that moment. How a scene opens and
closes is decided by the story, not by a template: nothing is fixed for the first or the last scene.

IMAGE MODEL. Pictures are made by Cloudflare FLUX.2 [klein] 4B (the NVIDIA models are switched off in shorts.yml; the free fallbacks only
fill gaps). It reads ONE plain-English text per picture, has no negative prompt, does not rewrite or enrich the prompt (what is written is what
it sees), and Cloudflare takes at most 2000 characters. Black Forest Labs' guidance for klein: write flowing prose like a novelist, not a tag
list; put the most important things first (subject and action before setting before style); say what the light is (source, direction,
quality, temperature), because lighting changes the picture more than anything else.

IMAGE FIELDS. Each scene has an "image" object; pipeline/image_fields.py merges the fields into one text in this fixed order, one sentence
each: framing, characters, action, setting, light, mood, style (the picture first, the art style last). An extra field is added after them.
negative, refs and ref_note are never merged (see below). Fields are plain English prose, positive words only, written fresh for their own
scene because the model sees one picture at a time and has no memory.
  framing     shot type, camera angle, distance ("Medium shot at eye level.")
  characters  the CAST first, as a count ("Exactly four figures: ..."), then each figure with its full look (head shape, height against the
              others, face, exact clothes and colors, accessories, one distinctive marker), where it stands and how big it is. Any number of
              characters is fine. Paste each recurring character's look in the same words every time.
  action      pose of each body, what each hand holds or does, where the eyes look, eyebrows, mouth, the visible emotion, motion
  setting     foreground, midground, background; every object with size, material, color and position; exact counts
  light       time of day, light source and direction, quality (soft, hard, rim, dappled), warm versus cool areas
  mood        the mood in a phrase and what the eye should land on first
  style       the ART STYLE ONLY (medium, paper, line, shading, palette) in ONE sentence with no '. ' inside it; put it once in image_defaults.
              It never names characters, figures, faces or a subject, so a picture without a stick figure does not get one. Where a stick
              figure appears, the characters field of that scene describes how it looks.
  negative    optional, only for a model with its own negative field; never merged into the text
  refs        optional list of reference images, see REFERENCES
  ref_note    required with refs: one short sentence that says what each reference image is, in the order of refs

COMPOSITION. Chosen per scene; a subject does not have to be centered. The reel shows the picture as a SQUARE on a black background with
the captions under it, so the picture is made 1:1; never ask for landscape, wide, 16:9, panoramic or tall vertical shapes.

CAST DISCIPLINE (what stops stray figures). The model draws whatever the prompt lets it imagine, so every prompt names exactly who and what
is in the picture: write the count and the list ("Exactly one figure and one lion: ..."). Only characters present at that beat of the story are
in it: no unnamed crowd, no blurred bystanders, no extra people "in the background" unless the story needs them and they are counted. A story
with four travellers has four stickmen in every picture they appear in. A scene without a character has no figure words at all. Check every
scene against the story before pushing: who is really there at this moment?

DIRECT WORDING. Say what is meant in plain words ("a lion skeleton of pale ivory bones", "a roaring lion with an open mouth"). Do not use
a roundabout phrase to dodge a filter that is not there. Cloudflare FLUX.2 klein has no prompt rewriter and the skeleton, the roar or the
forest are not blocked by it. Soften only what is really graphic: gore, wounds, nudity, real people, brands, anything harmful to a child.
When a story beat is too hard to show, show it by what is left behind (rolled scrolls and empty sandals in mist, paw prints leading away).
The spoken narration is never filtered.

WORDS. Describe only what IS visible, in positive words. Never write no, not or without: there is no negative prompt, so a negated word can
make the model draw that thing. Never ask for words, letters, signs, labels, numbers, logos or watermarks (the renderer adds the captions);
draw a sign as plain wavy scribble lines.

REFERENCES (new). FLUX.2 klein takes up to 4 reference images, so a character can look the same in every scene.
  1. reference_sheets: one entry per recurring character, animal, object or place, written with the same fields as a scene (a plain empty
     background, the whole figure, a clear neutral pose, the exact look). They are made first and kept. Group sheet: a lineup of the characters that
     usually appear together (it uses ONE of the 4 reference slots for many figures).
  2. a scene lists up to 4 refs: sheet ids, or "scene:N" for the picture of an EARLIER scene (N counted from 1, only for a scene that
     must continue the look of a previous picture, such as the same tree or the same room). Order matters: ref_note says "Image 0 is the
     guide, image 1 is the forest ...", indexed from 0 in the order of refs.
  3. The prompt STILL describes everything it shows in full. The references are help, not a replacement: if a sheet cannot be made, or a
     provider takes no reference images, the picture is made from the text alone and must still come out right. The ref_note is used only when
     every reference could be attached.
  4. Say in the ref_note what to keep (the looks) and let the other fields say what changes (pose, place, light). Scenes that wait for an
     earlier scene picture start when it is ready; the others run in parallel.
  5. Pick refs by who and what is visible: the characters in the picture first, then the place. A scene with nothing recurring gets no refs.

2000 CHARACTER RULE. What is sent (the merged text of one scene, the full stops and spaces the merge adds included, plus the ref_note when
there are refs) is at most 2000 characters. NOTHING IS CUT FOR YOU: a scene over 2000 stops the run at once with the size of every field. Every
scene and every reference sheet is WRITTEN to fit. Aim for about 900 to 1700: dense concrete phrases (a size, a color, a position, an object,
an expression) instead of filler ("a beautiful scene of", "very", "in the style of"). Keep what changes the picture, drop what the model
would draw the same anyway. A scene needs at least 40 characters of field text.

CONSISTENCY. Before writing prompts, write a _character_bible key (ignored by the renderer): one fixed description for every recurring character,
animal, object and place, each with proportions, exact colors and one distinctive marker. Paste the same words into every prompt that shows it
and into its reference sheet; never write 'the same man' or 'as before'. One palette family and a logical time of day across the story.
Neighbouring prompts differ in framing and composition unless the story needs the same.

The mood picks the background music (only when bgm is true): one random song named <mood>_NN or neutral_NN in music_hindi/ (see music_picker.py).
The whole package travels in the PACKAGE environment variable (about 128 KB at most), so keep it compact.

Same checks as the n8n 'Claude Package' node.
"""
import json

from . import image_fields, script

MAX_PROMPT = 8000   # safety ceiling only (a runaway older prompt); not a style limit. Keep in step with the cut in pipeline/nvidia_image.py
IMAGE_MAX = image_fields.CF_PROMPT_MAX   # 2000: the merged image fields of one scene must fit this, nothing is cut for a package written with fields
MUSIC_MOODS = ('motivational', 'emotional', 'neutral')
_TRUE = ('1', 'true', 'yes', 'y', 'on')


def _s(v):
    return str(v if v is not None else '').strip()


def _flag(v):
    if isinstance(v, bool):
        return v
    return _s(v).lower() in _TRUE


def parse(raw):
    """Returns {'prep', 'scenes', 'hook', 'style_name', 'voice_style', 'random_bg', 'bgm'}; raises RuntimeError with a readable message when the package is unusable.
    A scene written with image fields comes back with image_prompt (the fields merged into one text, at most IMAGE_MAX characters or the package is
    refused) and image_fields (the fields themselves, refs and ref_note included)."""
    try:
        b = json.loads(raw)
    except ValueError as e:
        raise RuntimeError('package is not valid JSON: ' + str(e)[:120])
    if not isinstance(b, dict):
        raise RuntimeError('package must be a JSON object')
    title, description = _s(b.get('title')), _s(b.get('description'))
    if not title:
        raise RuntimeError('package: title is missing')
    if not description:
        raise RuntimeError('package: description is missing')
    mood = _s(b.get('mood')).lower()
    if mood not in MUSIC_MOODS and mood not in script.MOODS:
        raise RuntimeError('package: mood must be one of ' + ', '.join(MUSIC_MOODS))
    in_scenes = b.get('scenes') if isinstance(b.get('scenes'), list) else []
    if not in_scenes:
        raise RuntimeError('package: scenes list is empty')
    defaults = image_fields.clean(b.get('image_defaults'))
    sheets = image_fields.sheet_fields(b.get('reference_sheets'), defaults)
    for sid, sf in sheets.items():
        n_sheet = len(image_fields.merge(sf))
        if n_sheet > IMAGE_MAX:
            raise RuntimeError('package: reference sheet "' + sid + '" is ' + str(n_sheet) + ' characters, the limit is ' + str(IMAGE_MAX))
    too_long = []
    scenes = []
    for i, s in enumerate(in_scenes):
        s = s if isinstance(s, dict) else {}
        n = _s(s.get('narration'))
        fields = image_fields.scene_fields(s, defaults)
        p = image_fields.merge(fields) if fields else _s(s.get('image_prompt'))
        if not n:
            raise RuntimeError('package: scene %d has no narration' % (i + 1))
        if not _flag(b.get('allow_latin')) and script._has_latin([{'narration': n}]):
            raise RuntimeError('package: scene %d narration has Latin letters; write English words in Devanagari' % (i + 1))
        if len(p) < 40:
            raise RuntimeError('package: scene %d has no usable image description (image fields or image_prompt)' % (i + 1))
        if fields:
            bad = image_fields.ref_problem(fields, i, sheets)
            if bad:
                raise RuntimeError('package: scene %d %s' % (i + 1, bad))
        if fields and image_fields.sent_len(fields) > IMAGE_MAX:
            sizes = ', '.join('%s %d' % (k, len(v)) for k, v in fields.items() if k not in image_fields.NON_TEXT)
            too_long.append('scene %d is %d characters (%s%s)' % (i + 1, image_fields.sent_len(fields), sizes,
                                                                  ', ref_note ' + str(len(fields.get(image_fields.REF_NOTE_KEY, ''))) if fields.get(image_fields.REFS_KEY) else ''))
        entry = {'narration': n, 'image_prompt': p[:MAX_PROMPT]}
        if fields:
            entry['image_fields'] = fields
        scenes.append(entry)
    if too_long:
        raise RuntimeError('package: the image fields of ' + str(len(too_long)) + ' scene(s) are over the ' + str(IMAGE_MAX) +
                           ' character limit once merged, and nothing is cut for you, so write them shorter: ' + '; '.join(too_long[:6]) +
                           (' ...' if len(too_long) > 6 else ''))
    sent_fields = [sc.get('image_fields') for sc in scenes]
    prep = script.prepare_narration({'title': title, 'description': description, 'hashtags': b.get('hashtags'),
                                     'tags': [_s(t) for t in (b.get('tags') or []) if _s(t)] if isinstance(b.get('tags'), list) else [],
                                     'mood': mood, 'scenes': scenes})
    out_scenes = []
    for i, s in enumerate(prep['scenes']):
        entry = {'narration': _s(s['narration']), 'image_prompt': _s(s['image_prompt'])}
        f = s.get('image_fields') if isinstance(s.get('image_fields'), dict) else None
        if not f and len(prep['scenes']) == len(sent_fields):
            f = sent_fields[i]
        if f:
            entry['image_fields'] = f
        out_scenes.append(entry)
    scenes = out_scenes
    hook = b.get('hook')
    if isinstance(hook, dict):
        hook = {'line': _s(hook.get('line') or hook.get('text')), 'focus': _s(hook.get('focus'))}
    elif isinstance(hook, str):
        hook = _s(hook)
    else:
        hook = None
    return {'prep': prep, 'scenes': scenes, 'hook': hook or None,
            'style_name': _s(b.get('art_style') or b.get('artStyle'))[:80] or 'illustration',
            'voice_style': _s(b.get('voice_style') or b.get('style_instruction') or b.get('gemini_style')),
            'random_bg': _flag(b.get('random_bg')) or _s(b.get('background')).lower() == 'random',
            'bgm': _flag(b.get('music')) or _flag(b.get('bgm'))}
