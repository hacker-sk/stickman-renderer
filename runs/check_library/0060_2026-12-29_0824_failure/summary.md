# Run #0060: Check asset library: FAILURE

- Title: Code video reels: own model order, keep big models, OpenRouter as bac…
- Trigger: push (event push, by hacker-sk)
- Started: 29 Dec 2026 08:24 IST, took 2m 30s
- Branch / commit: code-reel-model-order / 103dda4
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52436766270 (run number 12, attempt 1)
- Failed step: Save the report
- Times inside the .log files are UTC

## Jobs and steps

### check: failure (2m 26s, runner: GitHub Actions 1000001510)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/checkout@v4 (4s)
- ✅ Run actions/setup-python@v5 (0s)
- ✅ Run actions/setup-node@v4 (5s)
- ✅ Install the test browser (35s)
- ✅ Draw every item (1m 31s)
- ❌ Save the report (2s)
- ⏭️ Post Run actions/setup-node@v4 (0s)
- ⏭️ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- failure: Process completed with exit code 1.

## Error lines (last 40)
~~~
01_check.log:666: 02:57:18 ##[error]Process completed with exit code 1.
~~~

## Around the failure in 01_check

~~~
02:55:45   Python3_ROOT_DIR: /opt/hostedtoolcache/Python/3.11.18/x64
02:55:45   LD_LIBRARY_PATH: /opt/hostedtoolcache/Python/3.11.18/x64/lib
02:55:45 ##[endgroup]
02:55:46 files: core.js, animals.js, animals_more.js, animals_wild.js, body.js, effects.js, effects_more.js, people.js, people_groups.js, people_more.js, places.js, places_india.js, places_more.js, places_scenes.js, things.js, things_india.js, things_more.js, things_world.js
02:55:46 items: bg 69, who 73, animal 54, thing 174, fx 48
02:55:46 bg: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave mandir mandap mela cricket_ground courtroom bank police_station library_room gameshow panchayat train_coach bus_stop diwali holi dhab
02:55:46 who: baby man woman boy girl dada dadi king farmer doctor scientist soldier sadhu student merchant crowd cheering men_group women_group kids students villagers family friends office_team workers police_team soldiers doctors scientists wedding queue protest audience student2 student3 college
02:55:46 animal: cow dog cat crow peacock parrot elephant monkey snake fish tiger butterfly frog goat turtle flamingo chick bat hyena eagle camel horse lion rabbit owl crocodile shark bee leopard wolf jackal deer buffalo donkey zebra giraffe bear sheep pig swan duck hen rooster sparrow penguin whale
02:55:46 thing: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money_bag chest kite dhol ball bag umbrella ladder key scroll crown sword shield we
02:55:46 fx: wiring rain snow fireflies leaves bubbles confetti smoke fire sparkle burst ripples speed ray arrow mark tag say think zoom split bars count timeline ring cross zzz notes hearts dim stone crust crystals evaporate splash lightning wind dust sunrays flow stamp meter vignette grain halfton
02:55:46 [library] 418 items loaded
02:55:46 prompt grows by 5947 characters
02:55:46 options listed: flamingo{pose:"stand"|"feed"|"fly"} neuron{k:0..1,color} bulb{on:false} book{open:0..1} clock{speed} hourglass{k:0..1} bicycle{move:true} coins{count} chest{open:0..1} ball{bounce:true} hut{lit:true} rocket{fly:true} brain{glow:true} thermometer{k:0..1} signboard{text} door{
02:55:46 library text: 5867 characters, for Groq 2036
02:57:16 draw calls tested: 781
02:57:16 sample scene passes the scene test
02:57:16 sample scene audit: clean
02:57:16 picture review sheet renders
02:57:16 [library] library used in 2 of 2 scenes as written | places 2, people 2, animals 2, objects 2, effects 2 | storyboard told: no, kit told: no
02:57:16 finished page rendered
02:57:16 FAILURES: 0
02:57:16 ##[group]Run git config user.name "github-actions[bot]"
02:57:16 git config user.name "github-actions[bot]"
02:57:16 git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
02:57:16 git add state/library_check.txt || exit 0
02:57:16 git commit -m "Library check report [skip ci]" || exit 0
02:57:16 git pull --rebase --autostash origin main && git push origin HEAD:main
02:57:16 shell: /usr/bin/bash -e {0}
02:57:16 env:
02:57:16   pythonLocation: /opt/hostedtoolcache/Python/3.11.18/x64
02:57:16   PKG_CONFIG_PATH: /opt/hostedtoolcache/Python/3.11.18/x64/lib/pkgconfig
02:57:16   Python_ROOT_DIR: /opt/hostedtoolcache/Python/3.11.18/x64
02:57:16   Python2_ROOT_DIR: /opt/hostedtoolcache/Python/3.11.18/x64
02:57:16   Python3_ROOT_DIR: /opt/hostedtoolcache/Python/3.11.18/x64
02:57:16   LD_LIBRARY_PATH: /opt/hostedtoolcache/Python/3.11.18/x64/lib
02:57:16 ##[endgroup]
02:57:17 [code-reel-model-order d9ced33] Library check report [skip ci]
02:57:17  1 file changed, 11 insertions(+), 11 deletions(-)
02:57:17 From https://github.com/hacker-sk/stickman-renderer
02:57:17  * branch            main       -> FETCH_HEAD
02:57:17  * [new branch]      main       -> origin/main
02:57:18 Auto-merging jobs/auto_code_run.json
02:57:18 CONFLICT (add/add): Merge conflict in jobs/auto_code_run.json
02:57:18 Auto-merging pipeline/code_library.py
02:57:18 CONFLICT (add/add): Merge conflict in pipeline/code_library.py
02:57:18 Auto-merging pipeline/code_reel_chain.py
02:57:18 CONFLICT (add/add): Merge conflict in pipeline/code_reel_chain.py
02:57:18 Auto-merging pipeline/code_reel_guard.py
02:57:18 CONFLICT (add/add): Merge conflict in pipeline/code_reel_guard.py
02:57:18 Auto-merging pipeline/code_reel_probe.py
02:57:18 CONFLICT (add/add): Merge conflict in pipeline/code_reel_probe.py
02:57:18 Rebasing (1/2)
02:57:18 error: could not apply 103dda4... Code video reels: own model order, keep big models, OpenRouter as backup, accept A.fx background
02:57:18 hint: Resolve all conflicts manually, mark them as resolved with
02:57:18 hint: "git add/rm <conflicted_files>", then run "git rebase --continue".
02:57:18 hint: You can instead skip this commit: run "git rebase --skip".
02:57:18 hint: To abort and get back to the state before "git rebase", run "git rebase --abort".
02:57:18 hint: Disable this message with "git config set advice.mergeConflict false"
02:57:18 Could not apply 103dda4... # Code video reels: own model order, keep big models, OpenRouter as backup, accept A.fx background
02:57:18 ##[error]Process completed with exit code 1.
~~~
