# Stock Video package (jobs/stock.json)

Write a new package here and push it: that starts the Stock Video workflow. To save a package without rendering, put
`[skip ci]` in the commit message, then start it later from Actions > Stock Video > Run workflow. The result of the
last run is in jobs/stock_report.md (what each scene used, footage scores, sounds, warnings, where the time went) and
jobs/stock_run_log.txt (every step).

## House style (fixed by Shrikant)
- NEVER one background track across the video, and never his own music library. All sound comes from the providers:
  effects, meme sounds, and short background sounds (`ambience`).
- A background sound is NOT needed on every line. Use one only to raise the impact of a particular line or phrase,
  timed to that moment. Most lines have none. It must suit the mood: comic for a roast, not documentary music.
- The package decides the timing of sound: along the narration on the punch word, or in silence (narration off, only
  a background sound or effect playing) when the script or punchline calls for it. Silent pauses are intentional.
- No glitch effect. No effect or transition without a reason; the default is a hard cut on a still frame, with a
  zoom only on a trigger word.
- Footage must be the most relevant option. If nothing fits, rewrite the search or the visual idea first; a big-words
  screen only when the words themselves are the point.
- A layer only when it adds a joke, a clue or emphasis. The package decides how many show at once.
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
9. Sound: over narration the voice is always on top. An effect needs a visible event or a joke; usually one per
   scene at most. A background sound (suspense, curiosity, adventure, fear, awkward crickets) starts on the phrase
   it lifts (`on`) and stops when that moment ends (`until` or `dur`). A meme sound with talking in it goes in a
   pause (`pause_after` on the scene, `at: pause` on the sound), never over the narration.
10. No automatic re-check of the rendered video (it would use up the Gemini limit). Get it right in the package:
    show Shrikant the scene plan (picture, joke or meaning, sound, timing) before rendering.

## Top level
`title`, `genre` (general, history, science, comedy, roast, thriller, crime, education, what_if, compilation),
`format` (landscape, vertical),
`captions`, `voice_style`, `audience`, `selftest`, `timing` (see Timing), `scenes`.

## Scene
- `narration`: the spoken line.
- `search`: English queries, best first (up to 3). `visual`: exactly what the picture must show.
- `type`: auto, video, image, meme (GIF), art, archive, space, color, words (kinetic text; optional `words`: phrases
  whose first word is in the narration).
- `source`, `on` (trigger word), `focus_on`.
- `move`: static, slow_in, slow_out, dolly, pan_left, pan_right, pulse, punch_in, snap_zoom, crash_zoom, focus, shake.
- `look` / `fx`: bw, sepia, warm, cold, red, vivid, dark, vignette, grain, old_film, vhs, letterbox, mirror, slowmo,
  freeze, flash, bw_hit, red_hit, invert, blur_hit.
- `transition`: cut, flash, fade, whip, blur, zoom, static (TV noise, for a change of section).
- `frame` (scene or cut): tv, phone, laptop, polaroid, cinema, post (drawn), or green:tv, green:phone,
  green:billboard (green-screen clips found online). Stills, repeated clips and plain backgrounds get a frame or a
  moving overlay automatically.
- `pause_after`, `pause_before`, `pauses`: silences (see Timing).
- `sfx`: names or objects. Object fields: `name`, `search` (up to 3 queries), `want` (what it should do), `on`
  (trigger word), `volume` (0.4 is normal), `kind: meme`, `land`, `at: pause`, `after`, `offset`, `dur`.
  Along the narration, a sound starts as its word ends and drops while the voice speaks. pop, ding, boom, whoosh,
  static and heartbeat sit on the word; riser leads up to it. `land`: start, end or before overrides this.
  Built in: static, pop, ding, boom, whoosh, riser, scratch, heartbeat; other names are searched and scored.
- `ambience`: a background sound for a moment in this scene: {name, search, want, volume, on (word it starts on),
  until (word it ends on) or dur (seconds), scenes (if the moment runs on), pause, after, lead, tail, fade_in,
  fade_out}. Without `on` it starts with the scene, more quietly. It plays once and is never looped.
- `layers`: `kind`, `on`, `dur`, `pos`, `size`, `anim`.
  - card: `title`, optional `label`, optional `search` (picture).
  - text: `text`, or `symbol` ("?") to pop it around the subject.
  - title: numbered heading bar along the bottom (`number`, `text`).
  - sticker: round picture in a corner (`search` or `url`).
  - model: a turning 3D model (`search`, a simple object name such as chair, clock, camera).
  - meme, reddit, memegen, emoji, icon, image, greenscreen, overlay, arrow, circle.

## Timing
Every field is optional; leave it out to keep the preset.

Pauses (silence = narration off; only a background sound or effect may play):
- `pause_after`: exact seconds of silence after the line, with or without a sound. `"auto"` = length of its pause
  sound. Without `pause_after` there is no silence after the line.
- `pause_before`: silence before the line (the previous scene's picture is still showing, except in scene 1).
- `pauses`: silences inside the line, e.g. `[{"after": "word", "seconds": 0.8}]` (`seconds` may be `"auto"`). Where two
  words run together this may clip a word: the report flags it, so listen.

Sounds in a pause:
- `sfx` with `"at": "pause"` plays in the silence after the line. Add `"after": "word"` or `"after": "start"` for the
  other pauses. `offset`: seconds into the pause before it starts. `dur`: how long it plays. The scene must have that
  pause, or the sound plays along the narration.
- `ambience` `pause`: `"stop"` (preset: ends at a silence), `"through"` (continues across it), `"only"` (plays only
  in the silence; `after` picks which).
- `ambience` `lead` 0.15 and `tail` 0.35: seconds before the first word and after the last. `fade_in` (0.05 with
  `on`, else 0.5), `fade_out` 0.5.

Whole video, `"timing": {...}`:

| name | preset | meaning |
|---|---|---|
| max_gap | 0.45 | natural voice gaps longer than this are shortened |
| keep_gap | 0.3 | what they are shortened to |
| tail | 0.6 | seconds after the voice at the end of the video |
| bed_lead, bed_tail, fade_in, fade_out | as above | background sound timing |
| bed_seconds | 20 | longest background sound |
| sound_seconds | 3 | longest effect |
| meme_seconds | 4.5 | longest meme sound or "auto" pause |
| sound_db | -4 | effect level against the voice |
| duck | 0.45 | effect level while the voice speaks |
| bed_db, phrase_bed_db | -18, -12 | background level, without and with `on` |
| shot_max, shot_min, still_max | 2.8, 0.8, 2.0 | picture lengths in scenes without `cuts` |

## Directing a scene yourself
The engine renders these as written.
- `cuts`: list of visuals in order. Each: `on` (word it starts on; the first starts with the scene), `search`,
  `visual`, `type`, `source`, `focus_on`, `move` (none = still), `hit` (word the move and `fx` fire on), `look`, `fx`,
  `frame`, `transition`, `fallback`. Any number; no automatic re-cutting. A short clip is followed by the next best
  clip found for the scene; if none is left and over 1.5 s remain, a `fallback` visual fills it.
- `on`, `until`, `hit` and `after` are ONE word of the narration.
- `fallback` (on a cut or a scene): what to show if the search finds nothing, tried in order. Each is a metaphor or
  meme search (`search`, `visual`, `type`), a 3D object (`type: model`, `search`) or `text` to put on screen (a fact
  goes here, checked by you). Without it, or if it fails too, Gemini suggests a metaphor, meme or object, and the
  spoken words are shown as a last resort.
- A scene's own `fx` still fire on its `on` word when the scene has `cuts`. `move: "none"` means no movement.
- `layers`: any number, drawn in list order (later on top); text, arrows and circles are always above pictures.
  `until` (end word) instead of `dur`; `pos` may be [x, y] from 0 to 1. Give each a `pos` when several show at once.
  A clip leaves when it ends unless `loop: true`. A layer stays inside its own scene, so make the scene longer
  (with `cuts`) for a layer that must last across several visuals.
- `ambience` may be a list.

## How sounds are chosen
Freesound, Openverse, MyInstants and the sound sites are searched; their titles, tags, length and popularity make a
shortlist of 3; one Gemini call listens to all of them and scores them. Under 6/10 is not used. If Gemini cannot
score (rate limit or error), the best of the shortlist is used, or the built-in sound for a built-in name.

## If something fails
A failed check or search never stops the video: it uses the next best thing and the report says what happened.
A voice that fails the length check is still used (`VOICE CHECK FAILED` in the report: listen before posting).
Only a voice that cannot be made at all stops the run.

## Sources
API libraries (keys as repo secrets), download-page sites (pipeline/stock_web.py) and own files in my_assets/.
`pipeline/stock_probe.py` (push jobs/probe.json) reports which sources work: see jobs/probe_report.md.
