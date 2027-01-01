# Stock Video package (jobs/stock.json)

Write a new package here and push it: that starts the Stock Video workflow. The result of the last run is in
jobs/stock_report.md (what each scene used, footage scores, warnings).

## House style (fixed by Shrikant)
- NEVER background music. Only sound effects, and only where they add something.
- No glitch effect. No effect or transition without a reason; the default is a hard cut and a slow zoom.
- Footage must be the most relevant option. If nothing fits, rewrite the search or the visual idea first; a big-words
  screen only when the words themselves are the point.
- A layer only when it adds a joke, a clue or emphasis. Most scenes have none. One picture layer per scene at most.
- Captions are off unless `captions: true`.
- Landscape 1920x1080 unless `format: vertical`.
- Comedy, roast and compilation scenes look for reaction clips (memes) before stock footage.

Style of his example videos: a hook, then clips and memes as visual answers to each line, punch-in zoom on a face,
question marks popping around a confused face, a headline card over a clip, big word-by-word text on a dark background.

## Editing rules (check every package against these before pushing)
1. Plan before searching. Give each scene one job: hook, setup, example, turn, punchline or payoff.
2. Reason test. For every layer, effect, sound and transition, say in one sentence what it adds to the story or the
   joke. If you cannot, remove it. Never add something only to try out a feature.
3. Picture the meaning of the line, not its nouns. Metaphors and memes answer the line; a joke is setup, then
   reaction, and the reaction lands on the punch word, not before it.
4. Timing. Change the picture on the key word. Shots run about 1.5 to 4 s; a layer stays long enough to read
   (about 1.5 to 3 s); leave a short beat after a punchline.
5. Layout and size. Leave `pos` empty and the layer is placed beside the subject, where the footage is calmest.
   Put it on the subject only when that is the point (`pos: subject`, arrow, circle, question marks). Size follows
   importance.
6. Movement goes somewhere: zoom toward a face or detail, slow pan or zoom on still art. No random shake.
7. VFX: prefer green-screen clips (Pixabay videos among them), placed where the action happens.
8. 3D: prefer a 3D-render video clip. Use a floating model only when the object is the point and no footage shows it.
9. Sound: the voice is always on top. A sound needs a visible event or a joke and starts on it. Usually one per
   scene at most. Levels, fade-out and the cut at the scene's end are automatic (`volume` 0.4 is normal).
10. No automatic re-check of the rendered video (it would use up the Gemini limit). Get it right in the package:
    show Shrikant the scene plan (picture, joke or meaning, sound, timing) before pushing.

## Top level
`title`, `genre` (general, history, science, comedy, roast, thriller, crime, education, what_if, compilation),
`format` (landscape, vertical),
`captions`, `voice_style`, `audience`, `selftest`, `scenes`.

## Scene
- `narration`: the spoken line.
- `search`: English queries, best first (up to 3). `visual`: exactly what the picture must show.
- `type`: auto, video, image, meme (GIF), art, archive, space, color, words (kinetic text; optional `words`: phrases
  whose first word is in the narration).
- `source`, `shots` (1-6), `on` (trigger word), `focus_on`.
- `move`: static, slow_in, slow_out, dolly, pan_left, pan_right, pulse, punch_in, snap_zoom, crash_zoom, focus, shake.
- `look` / `fx`: bw, sepia, warm, cold, red, vivid, dark, vignette, grain, old_film, vhs, letterbox, mirror, slowmo,
  freeze, flash, bw_hit, red_hit, invert, blur_hit.
- `transition`: cut, flash, fade, whip, blur, zoom, static (TV noise, for a change of section).
- `frame`: tv (the clip plays on a television screen).
- `sfx`: names or {name, on, volume}. Built in: static, pop, ding, boom, whoosh, riser, scratch, heartbeat; other names are searched.
- `layers`: `kind`, `on`, `dur`, `pos`, `size`, `anim`.
  - card: `title`, optional `label`, optional `search` (picture).
  - text: `text`, or `symbol` ("?") to pop it around the subject.
  - title: numbered heading bar along the bottom (`number`, `text`).
  - sticker: round picture in a corner (`search` or `url`).
  - model: a turning 3D model (`search`, a simple object name such as chair, clock, camera).
  - meme, reddit, memegen, emoji, icon, image, greenscreen, overlay, arrow, circle.

## Sources
API libraries (keys as repo secrets), download-page sites (pipeline/stock_web.py) and own files in my_assets/.
`pipeline/stock_probe.py` (push jobs/probe.json) reports which sources work: see jobs/probe_report.md.
