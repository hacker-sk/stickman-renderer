# Stock Video package (jobs/stock.json)

Write a new package here and push it: that starts the Stock Video workflow. The result of the last run is in
jobs/stock_report.md (what each scene used, footage scores, warnings).

## House style (fixed by Shrikant)
- NEVER background music. Only sound effects, and only where they add something.
- No glitch effect. No effect or transition without a reason; the default is a hard cut and a slow zoom.
- Footage must be the most relevant option. If nothing fits, the scene shows big words instead.
- A layer only when it adds a joke, a clue or emphasis. Most scenes have none. One picture layer per scene at most.
- Captions are off unless `captions: true`.
- Landscape 1920x1080 unless `format: vertical`.
- Comedy, roast and compilation scenes look for reaction clips (memes) before stock footage.

Style of his example videos: a hook, then clips and memes as visual answers to each line, punch-in zoom on a face,
question marks popping around a confused face, a headline card over a clip, big word-by-word text on a dark background.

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
