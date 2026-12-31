# Stock Video package (jobs/stock.json)

Write a new package here and push it: that starts the Stock Video workflow. The result of the last run is in
jobs/stock_report.md (which libraries work, what each scene used, warnings).

## Top level
`title`, `genre` (general, history, science, comedy, roast, thriller, crime, education, what_if, compilation), `mood`
(for the BGM library), `music` (optional search text for an online track instead), `bgm`, `captions` (true/false),
`voice_style`, `audience`, `selftest` (true only when checking the system), `scenes`.

## Scene
- `narration`: the spoken line.
- `search`: list of English queries, best first. `visual`: what the picture must show.
- `type`: auto, video, image, meme (footage is a GIF), art (museum works), archive (old films, photos), space (NASA), color.
- `source`: force one library (pexels, pixabay, mixkit, nasa, met, archive_video, wikimedia, videezy ...).
- `shots`: number of cuts in the scene (1-6).
- `on`: a word of the narration; the move and `fx` happen at that word.
- `move`: static, slow_in, slow_out, dolly, pan_left, pan_right, pulse, punch_in, snap_zoom, crash_zoom, focus, shake.
- `focus_on`: what to frame and zoom on ("the man's eyes", "the knife").
- `look`: replaces the genre look. `fx`: added at the `on` word. Names: bw, sepia, warm, cold, red, vivid, dark,
  vignette, grain, old_film, vhs, glitch, letterbox, mirror, slowmo, freeze, flash, bw_hit, red_hit, invert, blur_hit.
- `transition`: cut, flash, fade, whip, blur, glitch, zoom.
- `sfx`: list of names or {name, on, volume}. Built in: pop, ding, boom, whoosh, riser, glitch, scratch, heartbeat.
  Any other name is searched ("vine boom", "crow", "record scratch").
- `layers`: list, each with `kind`, optional `on` (word), `dur` (seconds), `pos` (center, top, bottom, tl, tr, bl, br, full),
  `size` (share of width), `anim` (pop, slide, shake, float).
  - meme: `search` (GIF libraries, falls back to an icon). reddit: `subreddit`. memegen: `template`, `lines`.
  - emoji: `emoji`. icon: `search`. image: `search`. any: `url`.
  - greenscreen: `search` (keyed out). overlay: `search` (fire, smoke, light leak, snow on black, screen-blended).
  - text: `text`. arrow, circle: point at the focused subject.

## Directing
- One idea per layer; do not cover the subject or the captions. Use a layer only when it adds a joke, a clue or emphasis.
- history: archive and art, slow moves, maps and portraits, circle or arrow on the key detail.
- science, education, what_if: show the thing, text for the number or term, focus on the detail, riser before the reveal.
- comedy, roast: short shots, set up then hit: punch_in + meme/emoji on the punch word, scratch + freeze + bw_hit.
- thriller, crime: few layers, dolly in, focus_on clues, heartbeat and riser, red_hit or glitch on the twist.
- compilation: one strong clip per item, whip transitions, a numbered text layer.
