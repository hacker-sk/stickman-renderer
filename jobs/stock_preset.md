# Stock Video presets, per-clip frames and text

These add to jobs/stock_guide.md, jobs/stock_timing.md and jobs/stock_control.md. Where they differ, this file is right.

## Frames and overlays
Default: off for every genre. Frames and overlays appear only when the package asks for them.
Pictures are generated only where the package has `"gen"` (jobs/stock_images.md).
Top-level `"auto_frames": true` turns on automatic ones for stills, repeated clips and plain backgrounds.

Any scene or cut can decide for itself. A cut beats its scene.

| On a scene or cut | Result |
|---|---|
| `"auto_frames": true` or `"frame": "auto"` | always gets a frame or overlay, moving clips too |
| `"auto_frames": false` or `"frame": "none"` | bare |
| `"frame": "tv"` (phone, laptop, polaroid, cinema, post, green:tv, green:phone, green:billboard) | that frame |
| `"frame": "overlay:light"` (overlay:dust, overlay:bokeh) | that overlay, bare if none is found |

## When no footage matches well
The best scored option from that line's own searches is used, or an unscored one if Gemini could not judge.
A stand-in or words on screen come only when the searches gave nothing usable, or from the package's own `fallback`.

## Genre presets
| `genre` | Colour | Between scenes | Longest shot | Footage audience |
|---|---|---|---|---|
| documentary | none | cut | 4.5 s | matches the subject |
| history | warm, vignette | fade | 4.5 s | matches the subject |
| story (stories) | vignette | fade | 4.0 s | as before |
| education (weather) | none | cut | 4.0 s | as before |
| thriller | cold, dark, vignette | fade | 4.0 s | as before |

Each also sets a narration style and a sound mood. `meme`, `fun`, `funny` and `entertainment` mean `comedy`.
Override any of it for the whole video (works for every genre):

`"preset": {"looks": [], "transition": "cut", "shot_max": 3, "audience": "...", "voice_style": "...", "sound_tone": "...", "auto_frames": true, "text": {}}`

Top-level `audience`, `voice_style`, `auto_frames` and `timing` win over the preset, as do a scene's `look`, `move` and
`transition`.

## Text colour and position
On a `text` layer: `"color"` (letters), `"bg"` (banner plate), `"pos"`: `top`, `center`, `lower` or `[x, y]` from 0 to 1.
Colours are `#RRGGBB` or white, black, yellow, red, orange, green, blue, purple, pink. Pops with a `symbol` or `style`
have no plate, so `bg` does not apply; `symbol` pops also ignore `pos`.

For the whole video: `"text": {"color": "yellow", "bg": "blue", "pos": "top", "caption_color": "white", "caption_pos": "lower"}`
(caption settings matter only with `"captions": true`).

## Long narration
Over 220 words the voice is made in parts, cut at scene ends, and joined. Each part is one voice request. The job limit
is 350 minutes; a very long package gets a warning to split it.
