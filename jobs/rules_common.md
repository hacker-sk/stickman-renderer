# Rules for EVERY Hindi Shorts package (read first, every time)

This file holds the rules that apply to every package, whatever makes the pictures: the story side, the shared look of the pictures, and how to write picture prompts for the PAID providers. Picture rules for the weak (open-weight and free) image models, with their render failure guards, live inside their own provider files (`rules_qwen_modal.md` and `rules_cloudflare.md`). What is different for each image provider is in that provider's own file (see the routing note in the `_instructions` key of `package.json`). There is no separate pictures file and no separate free-providers file.

Never write into these files anything about one story, one run or one scene, and never a one-off request from chat (a custom length, scene count, style, mode, song or prompt) or a lesson with story names or scene numbers: those apply to that package only. Change a rule file only when the user asks to change the rules, and then write the rule in general words; the history is in git. Where the docstring at the top of `pipeline/package.py` or any other doc differs, these files win; the renderer logic is documented at the top of `pipeline/image_fields.py`, `pipeline/image_mode.py`, `pipeline/qwen_modal.py` and `pipeline/gemini_grid.py`. There are no progress or notes files in this repo, so do not look for or write any.

## PROVIDER CHOICE (ask first, there is NO default provider)

No image provider is the default, and no provider setting is a default. The user decides both, in the very first command of the task (for example 'make the pending reel with the Gemini paid API, now mode').

1. BEFORE reading a provider file or writing anything, look in the user's first command for the image provider: qwen, cloudflare (with the free providers), gemini_paid, flow (Flow Laptop) or flow_cloud (Flow Cloud). If it names one, use it and do not ask.
2. If it names none, ask ONE short question first, asking which provider to use (list the five), and wait for the answer. Do no other work for the package before the answer: no reading of the provider file, no scene plan, no commit.
3. The same question also asks for the one setting each provider needs when the first command did not give it: for qwen the mode (toon, quality, balanced or fast); for gemini_paid the gemini_mode (now or batch); for flow_cloud or the long landscape package whether the images are made in the cloud or on the laptop. A mode or setting that is already stored in a file (for example `mode` in `pipeline/qwen_settings.json`) is only what the last switch left there: it is never an answer.
4. Never pick a provider or a setting yourself, never copy the image_mode of the package that is in `jobs/package.json` now or of an earlier reel, and never use what the code would fall back to when a key is missing. Every package always carries the image_mode the user chose.
5. The answer holds for the whole task (also for every package of a batch). A new task asks again, unless its first command names the provider.
6. Say in the reply which image_mode and settings the package has, that they came from the user, and which rule files you followed.

## READ FIRST

`jobs/package.json` is rewritten for every new reel, so any story, scenes or prompts that sit below its `_instructions` key belong to an OLD reel. First settle the image provider (PROVIDER CHOICE above). Before writing a package, read this file and the ONE provider file of the package's image_mode once, from the first line to the last, and then follow every rule, limit and guideline in them exactly, one by one, every time. Never build a new package by copying or imitating how an earlier package, its prompts, its scene length or its style were written: the old story is no guide, and the rules are the only guide, together with what the user asks for in the current chat for this package.

## PACKAGE FIELDS

Required: title, description, mood (motivational | emotional | neutral), scenes.

Optional: hashtags, tags, hook (string or {line, focus}), art_style (label only: the name of the art style the package uses, see ONE ART STYLE), voice_style (always write it, see VOICE STYLE), random_bg, bgm, bgm_profile (always write it, see BGM SYSTEM), bgm_song, image_defaults, image_mode (always write it), and the settings keys of the provider (for example gemini_grid, gemini_ratio, gemini_size, gemini_mode for gemini_paid, or flow_cloud for flow_cloud; each provider file lists its own).

Which keys a provider takes or refuses (reference_sheets, refs, ref_note, cf, cf_looks) is written in that provider's file. Any other key (for example _character_bible or _storyboard) is ignored by the renderer, so do not write one: there is no character bible; the look of a returning character, place or object is decided in chat while building the package and is written only inside the scene prompts. Keep the `_instructions` key at the top of every new package.

## VOICE STYLE

The Hindi voice is the Gemini prebuilt voice Puck (VOICE_NAME in `pipeline/voice_patch.py`), the user's permanent choice. The renderer always sends a fixed voice description first (a charismatic mid-20s Indian male narrator speaking natural, conversational Hindi with a modern urban Indian accent; crisp, clear, punchy Reels-storyteller delivery that opens with an engaging, slightly dramatic hook, turns grounded and matter-of-fact in the middle and ends on a serious, thought-provoking punchline; fast-to-medium pace with sharp, deliberate pauses; relatable, honest, unfiltered, never robotic or news-anchor like) and then the package's voice_style after it.

In EVERY package write voice_style as a paragraph of 3 to 4 lines (about 60 to 90 words) that directs the voice for THIS script, like a director briefing a stage actor. The style travels as ONE instruction for the whole script, so it has to name the moments where the voice changes.

THE OPENING MUST BE ALIVE (standing rule for every reel): the voice never opens as a flat, neutral read of the script, as if someone were just reading words off a page. The FIRST sentence of voice_style always directs the opening line itself, with one clear human emotion and one concrete vocal action that fits the hook (for example: lean in and hush the voice like sharing a shocking secret, a rising pitch on the twist word, a sharp breath, a held pause before the second line, a warm amused smile in the voice, a low steady urgency), so suspense, curiosity or feeling starts with the very first words and keeps moving with the story. The rest names the story's turning points in order (the build-up, the twist, the peak, the softest moment, the last line, and any closing offer or call-to-action line that follows the story) and says for each how the voice changes: faster or slower, louder or softer, brighter or darker, a pause, a catch in the voice. Use concrete vocal actions and feelings, never one-word tags, and give the closing offer or call-to-action its own brighter, friendlier delivery.

Write delivery guidance only: never repeat the voice description (age, accent, pace, the general hook, middle and punchline shape), never write a one-line tag such as 'warm and calm', never copy the same paragraph into two packages, and never leave voice_style out (the generic default style is only a fallback for packages that bring none).

Example for a patience story: 'Open the first line already alive, like an elder leaning in at dusk to share something he has kept for years: hushed and curious, rising on the word that holds the question, with a short pause after it. Stay unhurried and warm through the farmer's long months of waiting, letting the tiredness show in a softer, slower tone. Lift the voice with quiet joy at the sprout, then close the last line slowly and hopefully, with a soft pause before the send-to-that-person line.'

## BGM SYSTEM

The background song is chosen by the renderer, never by Claude from memory. `music_picker.py` ranks EVERY song in `music_hindi/music_library.json` against the story and the best one is used; the top 5 and their scores are printed in the render log. Claude's only job is to describe the KIND of song the story needs, with the package key bgm_profile: {"tags": ["emotional_story", "hope"], "energy": 2}.

- TAGS: 2 to 4 from this fixed list, most important first: sad, emotional_story, reflective, thought_provoking, society_truth, love_story, sweet_romance, friendship, separation, spiritual, motivational, hope, wisdom, fact, nostalgia, self_love, intense. Choose them by what the story FEELS like at its peak and at its last line, not by its topic or a genre label: any song can win any story it fits.
- Examples: a loss that ends in acceptance = emotional_story, hope; a hard truth about people = society_truth, thought_provoking, reflective; a quote or golden advice = wisdom, reflective, hope; a lover's story = love_story, separation (or love_story, sweet_romance); a friendship story = friendship, nostalgia; a fact or explainer = fact, thought_provoking; a loud motivating story = motivational, hope, intense.
- ENERGY: 1 very calm, 2 soft, 3 medium, 4 strong, 5 powerful (sad, separation, reflective stories 1 to 2; hope, friendship, sweet romance 3; motivational 4; intense 4 to 5).
- Always write bgm_profile in every package. The mood key is only a weak extra signal.
- bgm_song is optional and forces one song by its file name without .mp3 (example: "kun-faya-kun"); write it ONLY when the user names a song, otherwise leave it out so the ranking decides.
- The ranker also reads title, hook, description, hashtags and every narration line (and matches song motif words in the narration), so keep the wording true to the feeling.
- Never list file names, never write start seconds: songs longer than 90 seconds start 10 to 20 seconds in automatically (per-song start in the library) so the instrumental intro does not fill the reel, and the 1-minute older cuts start at 0. Keep bgm true. If the library or the ranking fails, the old random mood picker takes over, so a video never loses its music. Song details live in `music_hindi/music_library.json`; correct a song there, never in a package.

## NARRATION AND LENGTH

Devanagari only, no Latin letters (English words are written in Devanagari). The story is decided fresh for every package. An idea-only request gets a script of 15 to 45 seconds (about 40 to 125 spoken words); a request for an N-second reel gets about 2.8 spoken words per second (10 seconds = about 28 words); a script the user supplies is used word for word (when it runs longer than 45 seconds, say so in the reply and do not cut it unasked).

## REACH: HOOK, TITLE, TOPIC, ONE UPLOAD

These come from the channel's own Shorts analytics.

1. HOOK: the first 2 seconds carry the most emotional or surprising line of the story, with no greeting or slow set-up before it. In a user-supplied script keep the words as they are and make the first picture and voice_style carry the hook.
2. TITLE: a short Hindi title of at most 6 to 7 words that creates curiosity or emotion at a glance; never a long sentence or two titles joined by '|'.
3. TOPIC (when the user leaves it open): prefer relatable family moments, relationship truths and crisp Mahabharata or Krishna stories.
4. ONE UPLOAD PER STORY: before writing, check `reels/posted` and `jobs/done` for the same story, and tell the user if it is there. Push one final version of a story once; do not push or rerun it again unless the user asks, because each run can upload another copy that splits the views.

## SCENE PLANNING

There is no fixed number of scenes and no fixed seconds or words per picture, and the aim is high retention, so lean toward MORE pictures rather than fewer.

1. First read the whole script and mark every point where the picture can change: the hook, every new twist, reveal, new character, new place, new key word or turn in meaning, every change of stakes or feeling, and the last line.
2. Then also mark every pointed word or very short phrase that carries weight on its own (an opening phrase, a single item of a list, a contrast word, a number, a punch word, a quick set-up phrase), and every separate idea inside a long sentence.
3. Give each of these its own picture: a list of items can get one picture that shows them all together, and the action or result that follows can get its own separate picture showing what happens to them; a quick opener or a short punchy phrase may have its own picture even at 2 to 3 words. A fast run of such words gets quick, different pictures one after another, varied in shot size and in the part of the place so the quick cuts feel fresh.
4. Only a stretch where nothing changes in meaning, place or feeling shares one picture, and never leave more than about 4 seconds of narration on one picture when it holds a word or phrase that deserves its own. Never split a line into pictures that show the same thing: every picture must show something new the viewer has not just seen.
5. Cut the narration into scenes at these changes, at word, phrase, clause or sentence ends, keeping the script's own words, and keep every scene at least about 0.8 seconds long (about 2 spoken words), because the renderer holds a picture no shorter than that.
6. Before writing any prompt, plan in chat: the beats and key words, the number of scenes, what each picture shows, and what returns (characters, places, objects) so the whole reel is consistent.

## PICTURES: MEANING FIRST, PROGRESSION, CONSISTENCY

The goal is an entertaining reel that gets reach on Instagram, with good-looking pictures that follow the story, not a class or a life lesson.

For every picture first decide what the line REALLY means and what the viewer must understand or feel at that point, then choose one concrete, visible moment that carries that meaning, with real logic behind it. Do not draw the words literally when the literal picture says something else. Example: the line 'water is so soft, yet it cuts iron and cement like butter' means high-pressure water used as a cutting tool, so the picture shows a worker running a water-jet cutting machine, a thin bright jet slicing a thick steel plate or a concrete block with a clean cut edge and spray, and not a stream of water pouring over iron. In the same way a saying, a feeling, a comparison or an idea becomes a concrete moment of the story (a person doing something, a reaction, a place, an object being used), never a stock fist, face or symbol; a symbol or metaphor is added only when it carries the real meaning. Use the narration before and after the line to decide who is there and where. Use a new picture for every twist, reveal, new character and new key word to keep the story rich and moving.

CONSISTENCY: one art style for the whole reel (see ONE ART STYLE below), the same characters wherever they return, the same places and things wherever they return. Decide each returning character's look (age, body, face features, hair or head-cloth, clothes with one color per garment, one marker such as a cap or a bag) and each returning place's or object's look (material, colors) in chat, and paste the same short description into every scene prompt where it returns, in the same words; if a home is shown as a cement house it is that same cement house every time. Never write 'the same man' or 'as before'. Change a look only when the story itself changes it.

## PICTURES FOR EVERY PROVIDER

These rules are the same for every image provider, paid or weak, except where a rule says it is only for the weak providers.

### ONE ART STYLE (one per package, chosen from the saved styles)

Every package uses exactly ONE art style, and there are no presets and no mood, genre or mode variants. The styles the user has saved are listed under SAVED ART STYLES below, each with a name and its sentence. In EVERY package write "art_style": "<name of the style used>" and image_defaults.style = that style's sentence, word for word (the merge puts it last in every scene).

WHICH STYLE:

1. When the user names one of the saved styles, use that one.
2. When the user names no style, pick ONE of the saved styles at random for every package: by chance, not by the story's mood or genre and not always the first one. In a batch every package gets its own random pick, and two packages in a row do not get the same style while more than one style is saved. Say in the reply which style was picked and that it was a random pick.
3. When the user gives a new art style (a reference image or a written description) or tells you to write the prompts in a new art style, see USER-GIVEN ART STYLE below.

SAVED ART STYLES (the list grows only when the user says to save a style; never delete or reword a saved style unless the user asks):

- storybook: "Warm hand-drawn 2D storybook cartoon with clean dark ink outlines, smooth cel-shaded color with smooth gradient shading, rich saturated colors, a clear key light with gentle rim light on the edges, the far background blurred out of focus, picture filling the whole square frame"
- chibi-glow: "Cute soft chibi-style 2D illustration with thin soft dark-brown outlines and simplified rounded shapes, oversized round heads with small simplified features and a light rosy blush on the cheeks wherever a person or animal appears, smooth soft cel shading with gentle painterly gradients, rich saturated colors, a clear soft key light with gentle rim light on the edges, the far background blurred into dreamy soft bokeh, picture filling the whole square frame"

A saved style describes only how the picture is rendered. It never names characters, figures, faces, bodies or any subject, so a picture of an animal, an object or a place does not get a person in it; the one allowed form is a clause about how people or animals are drawn that starts with 'wherever a person or animal appears'. It names no time of day and no light color: colors and light come from each scene's setting and light fields. Do not edit a saved sentence per story. (The word "square" in it is an open point for the Flow providers and for a gemini_ratio other than 1:1; see their files.)

USER-GIVEN ART STYLE: when the user gives a new art style (a reference image or a written description) or tells you to write the prompts in a new art style, write that package's prompts, art_style label and image_defaults.style in the user's art style. This is for that one package only unless the user says to save it: never swap it into the code or into settings files, and never overwrite a saved style. When the user says to save it, add it to SAVED ART STYLES above as a new entry with a short name, its sentence written as rendering-only in the same form as the others (ending with 'picture filling the whole square frame'), in this file only; from then on it is one of the styles that can be named or picked at random. The next package without a named style picks at random from the saved styles. The guards of a weak provider's file (Qwen, Cloudflare and the free providers) still apply with a user-given or saved style; only the wording that would fight the style is dropped.

### INDIAN AUDIENCE (the user's standing choice)

The viewers are Indian, so every person wears Indian everyday clothes that fit the role and the season (kurta, dhoti, saree, dupatta, salwar, topi, turban, shawl, woollen sweater with a muffler in winter, rubber slippers). Every place, object and event comes from Indian life (a chai stall or cart, a mohalla or village lane, a courtyard with a charpai, a village well, a temple step, a railway platform, a rolling-shutter shop, a steel almirah, a steel tea glass or tiffin, a brass lota, a cycle rickshaw, a flat concrete roof with a water tank, a wooden gate, a dal-roti meal), never a generic foreign-looking place (cafe terrace, rooftop party, park bench under a lamp post, suburban house).

EFFORT: for every line decide in the plan what it really means and pick a specific Indian place and object that carry that meaning, a different one from the picture before; never a run of plain face close-ups, and never a picture that could belong to any story. After writing, reread each picture against its own line and replace any that is generic.

### LIGHT AND SHOTS

LIGHT IS NOT FIXED: a golden-hour sun with an amber sky and a gold rim is one possible light, not the default of the style. Choose the light of every picture from the time of day and the place of that moment in the story (clear daylight, bright morning, overcast, workshop or room light, a lamp, dusk, night with a moon, a phone glow) and let it change as the story moves, so a reel is not lit the same way in every picture. Never copy the light of a reference picture into other scenes; take only the look of the characters, the objects and their placing. Change the shot size at least every second picture (close on a face, medium, medium-wide, wide establishing, low angle, raised angle) and change the part of the place with it; never repeat a framing sentence in two pictures in a row.

### POSITIVE WORDS

Write only what is visible, in positive words. Soften only what is really graphic; show a hard beat by what is left behind. No real people, brands, nudity or gore.

### NO TEXT IN THE PICTURE (Qwen, Cloudflare and the free providers only)

This rule is for the weak providers only (image_mode "qwen" and "cloudflare", with the free providers pollinations and hfspace). The Gemini paid API, Flow Laptop and Flow Cloud have no such rule. For the weak providers: the models draw writing very well, so a signboard, banner, book page, phone screen or letter WOULD show text: write such an object only as 'a signboard with simple scribbled lines' and never ask for words, letters, numbers or logos (the renderer adds the captions). The guard about words that imply writing is in the provider file.

## PICTURES FOR THE PAID PROVIDERS (Gemini paid API, Flow Laptop, Flow Cloud)

These providers (image_mode "gemini_paid", "flow", "flow_cloud") are paid, high-quality models. They follow a plain description well and draw clean anatomy, objects and styles by themselves, so the weak-model render failure guards, the AUDIT, the count lines, the foreground lines and the banned-word lists of `rules_qwen_modal.md` and `rules_cloudflare.md` do NOT apply to them and must not be used to build a paid package.

How to write a paid prompt:

1. Describe in natural prose what the picture shows: who or what is there, what is happening, where, in what light and mood, as a director would brief an artist. Keep the fields (framing, characters, action, setting, light, mood; the renderer merges them into one text), one clear subject and action per picture.
2. Keep the chosen art style sentence (ONE ART STYLE) in image_defaults.style, the Indian audience choice, a light that fits each picture, a varied shot size, positive words only (all above).
3. CONSISTENCY still matters, because these models have no memory between pictures: paste each returning character's, place's and object's look in the same words in every picture where it returns (age, build, face, hair, clothes and colors), including pictures that land in different sheets or batches.
4. Length is a guideline, not a puzzle: about 500 to 1400 characters per scene; never pad and never trim a returning look to fit.
5. The sheets, panels and grid system exist ONLY for image_mode "gemini_paid" (see `rules_gemini_paid.md`); Flow Laptop and Flow Cloud make one picture per prompt and have no grid.
6. Paid checks before pushing: every beat has its picture; each picture shows the real meaning of its line (MEANING FIRST); the style sentence is word for word; returning looks are in the same words; people and places are Indian; the light and shot change from picture to picture; no real people, brands, nudity or gore; and the provider file's own checks are done.

## SCRIPT QUEUE (Speak app)

The intake (`reel_intake/run_intake.py`) saves every scraped script as `reels/queue/<id>.json` with the fields id, status (pending | made), title, created_at and transcript; `_seen.json` is bookkeeping, never a script. 'The latest script' = the pending file with the newest created_at (read the files, do not guess from the names). The transcript starts with 'Speaker 1:' (drop that label) and is used word for word, English words written in Devanagari, cut into scenes by SCENE PLANNING. After the package push mark the script made: update that file's status to made in a commit 'reel queue: mark <first 8 characters of the id> as made [skip ci]' and change nothing else in the file. For many scripts at once see `jobs/batch/README.md`.

## IMAGE MODE: WHO MAKES THE PICTURES

Write "image_mode" in every package. The value picks who makes the pictures FIRST, and every picture that maker did not make (failed, blocked, missing) falls down a fallback chain, so a video never loses a picture.

- NO DEFAULT: the value is the provider the user chose in the first command, or answered when asked (PROVIDER CHOICE above). Never write a value the user did not choose.
- "qwen": the own serverless Qwen-Image-2512 model on Modal (rules in `rules_qwen_modal.md`).
- "gemini_paid": the Gemini paid API pictures (rules in `rules_gemini_paid.md`).
- "cloudflare": Cloudflare or the free providers (Cloudflare, pollinations and hfspace are one group with one rule file, `rules_cloudflare.md`).
- "flow" (Google Flow on the home laptop, called Flow Laptop) or "flow_cloud" (Google Flow in a browser on a GitHub VM, called Flow Cloud): when the user asks for Google Flow pictures, and then ask or say which of the two.
- The mode is only this package key: no repository variable changes the mode or the provider order any more (FLOW_IMAGES, FLOW_RUNNER and SHORTS_IMAGE_ORDER were removed). A missing or unknown value makes the code fall back to qwen, so never leave the key out: always write the value the user chose. Spellings that also work are listed at the top of `pipeline/image_mode.py` and `pipeline/gemini_grid.py`.
- The environment variable IMAGE_MODE, when set, wins over the package key.

The provider files: `rules_qwen_modal.md` (weak model, with its picture rules and guards), `rules_cloudflare.md` (Cloudflare and the free providers, weak models, with their picture rules and guards), `rules_gemini_paid.md`, `rules_flow_laptop.md` and `rules_flow_cloud.md` (paid models, plain prompts).

Naming: the Gemini paid API (API requests with GEMINI_PAID_API_KEY) is NOT Google Flow (an app). Never call one by the name of the other, in a reply, a log or a rule.

## BUILD AND PUSH

1. Build the whole package in chat, run the provider file's own checks on every scene (for Qwen, Cloudflare and the free providers the AUDIT of that file; for the paid providers the paid checks above), then write it into `jobs/package.json` in ONE push of the whole file, with the `_instructions` key copied word for word at the top (the story fields are the only new part).
2. Set image_mode first, to the provider the user chose (PROVIDER CHOICE).
3. Pushing this file starts a render and posts to Buffer; once the package is created and has passed its checks, commit it right away to start the run without waiting for approval.
4. Keep the _rerun key as it is. The file holds only _rerun, the `_instructions` key and the one current story; a new package replaces the previous story completely.
5. A commit that only changes the `_instructions` key or the rule files (no new story) carries [skip ci] in its message, so it starts no render and no Buffer post.

