# Stock Video package controls

These add to jobs/stock_guide.md and jobs/stock_timing.md. Where they differ, this file is right.
Genre presets, per-clip frames and text colour are in jobs/stock_preset.md.

## Scenes without narration
A scene with no `narration` is kept and shown as a silent scene. It is left out only with `"skip": true`.

- Length: `seconds`. Without it, the total of the cuts' `seconds` (when every cut has one); without that, the length of
  its pause sound (capped by `meme_seconds`); with no sound, 2.5 s. `pause_before` and `pause_after` add to it.
- `sfx` plays inside the silence (`offset` and `dur` place it). `ambience` plays only inside it, or runs on when it
  has `scenes`.
- `cuts` work as usual, timed by `seconds` (each cut's length) or `at` (start, seconds into the scene). Cuts with
  neither share the time.
- `layers` use `at` (start) and `dur`.

## Changing footage during a silence or at a set time
On any cut after the first, in any scene:

- `"pause": "end"` starts the cut when the silence after the line begins. `"start"` is the silence before the line,
  and a word is the mid-line pause after that word. The scene must have that pause.
- `"at": 2.4` starts the cut 2.4 s into the scene.

Layers also take `at` in place of `on`.

## Automatic frames and overlays
See jobs/stock_preset.md: the default follows the genre, and each scene or cut can decide for itself.

## Green-screen frames
`green:tv`, `green:phone` and `green:billboard` are searched with several phrases. If no clip has a flat, still
screen, the drawn tv, phone or post frame is used and the report says so. To choose the clip yourself:
`"frame_clips": {"green:tv": "https://..."}`.

## Direct addresses
`url` works on a scene, on a cut, and on image, meme, reddit, sticker, greenscreen and overlay layers. `start` (seconds)
begins inside the clip for everything except stickers; up to 6 s are taken from that point. A cut with a `url` needs
no `search`. If the address fails, the search is used and the report says so.

## Weak sounds
A sound with no good match is not left out: the best scored one is used, and if nothing was found at first, a wider
search is tried. The report lists these as "weak sound used", so listen before posting.

## Still fixed
- The length follows the voiceover, so it is an estimate until the voice is made.
- One voice and style for the whole video.
- `card` pictures and `model` objects are found by search only.
