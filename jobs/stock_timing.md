# Timing fields for jobs/stock.json

All optional. Leave a field out to keep the preset. These replace the pause rules in stock_guide.md.
Silence = narration off; only a background sound or effect may play.

## Per scene
- `pause_after`: exact seconds of silence after the line, with or without a sound. `"auto"` = length of its pause sound.
- `pause_before`: silence before the line (the previous scene's picture is still showing, except in scene 1).
- `pauses`: silences inside the line, e.g. `[{"after": "word", "seconds": 0.8}]` (`seconds` may be `"auto"`).

## Per sound (`sfx`)
- `"at": "pause"`: play in the silence after the line. Add `"after": "word"` or `"after": "start"` for the other pauses.
- `offset`: seconds into the pause before it starts. `dur`: how long it plays.
- Without `at`, it plays along the narration (`on`, `land` as before).

## Per background sound (`ambience`)
- `pause`: `"stop"` (preset: ends at a silence), `"through"` (continues), `"only"` (plays only in the silence; `after` picks which).
- `lead` 0.15, `tail` 0.35: seconds before the first word and after the last.
- `fade_in` (0.05 with `on`, else 0.5), `fade_out` 0.5.

## Whole video: `"timing": {...}`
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
