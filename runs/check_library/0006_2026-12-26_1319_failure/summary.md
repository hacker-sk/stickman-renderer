# Run #0006: Check asset library: FAILURE

- Title: Code reels: draw every library item in the real page as a check; libr…
- Trigger: push (event push, by hacker-sk)
- Started: 26 Dec 2026 13:19 IST, took 1m 28s
- Branch / commit: main / f9dcd58
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/51917704772 (run number 1, attempt 1)
- Failed step: Draw every item
- Times inside the .log files are UTC

## Jobs and steps

### check: failure (1m 25s, runner: GitHub Actions 1000001200)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (6s)
- ✅ Run actions/checkout@v4 (3s)
- ✅ Run actions/setup-python@v5 (0s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Install the test browser (31s)
- ❌ Draw every item (35s)
- ✅ Save the report (2s)
- ⏭️ Post Run actions/setup-node@v4 (0s)
- ⏭️ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- failure: Process completed with exit code 1.

## Error lines (last 40)
~~~
01_check.log:666: 07:50:29 - A.fx("burst",{p:p}): Error: draws nothing
01_check.log:667: 07:50:29 ##[error]Process completed with exit code 1.
~~~

## Around the failure in 01_check

~~~
07:49:46 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                |  60% of 207.9 MiB
07:49:46 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                        |  70% of 207.9 MiB
07:49:46 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                |  80% of 207.9 MiB
07:49:46 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■        |  90% of 207.9 MiB
07:49:46 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■| 100% of 207.9 MiB
07:49:50 Chrome for Testing 161.0.8219.4 (playwright chromium v1260) downloaded to /home/runner/.cache/ms-playwright/chromium-1260
07:49:50 Downloading FFmpeg (playwright ffmpeg v1013) from https://cdn.playwright.dev/dbazure/download/playwright/builds/ffmpeg/1013/ffmpeg-linux.zip
07:49:50 |                                                                                |   0% of 2.2 MiB
07:49:50 |■■■■■■■■                                                                        |  10% of 2.2 MiB
07:49:50 |■■■■■■■■■■■■■■■■                                                                |  20% of 2.2 MiB
07:49:50 |■■■■■■■■■■■■■■■■■■■■■■■■                                                        |  30% of 2.2 MiB
07:49:50 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                                |  40% of 2.2 MiB
07:49:50 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                        |  50% of 2.2 MiB
07:49:50 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                |  60% of 2.2 MiB
07:49:50 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                        |  70% of 2.2 MiB
07:49:50 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                |  80% of 2.2 MiB
07:49:50 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■        |  90% of 2.2 MiB
07:49:50 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■| 100% of 2.2 MiB
07:49:50 FFmpeg (playwright ffmpeg v1013) downloaded to /home/runner/.cache/ms-playwright/ffmpeg-1013
07:49:50 Downloading Chrome Headless Shell 161.0.8219.4 (playwright chromium-headless-shell v1260) from https://cdn.playwright.dev/builds/cft/161.0.8219.4/linux64/chrome-headless-shell-linux64.zip
07:49:50 |                                                                                |   0% of 131.6 MiB
07:49:51 |■■■■■■■■                                                                        |  10% of 131.6 MiB
07:49:51 |■■■■■■■■■■■■■■■■                                                                |  20% of 131.6 MiB
07:49:51 |■■■■■■■■■■■■■■■■■■■■■■■■                                                        |  30% of 131.6 MiB
07:49:51 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                                |  40% of 131.6 MiB
07:49:51 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                        |  50% of 131.6 MiB
07:49:51 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                |  60% of 131.6 MiB
07:49:51 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                        |  70% of 131.6 MiB
07:49:51 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                |  80% of 131.6 MiB
07:49:51 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■        |  90% of 131.6 MiB
07:49:51 |■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■| 100% of 131.6 MiB
07:49:54 Chrome Headless Shell 161.0.8219.4 (playwright chromium-headless-shell v1260) downloaded to /home/runner/.cache/ms-playwright/chromium_headless_shell-1260
07:49:54 ##[group]Run python pipeline/check_library.py
07:49:54 python pipeline/check_library.py
07:49:54 shell: /usr/bin/bash -e {0}
07:49:54 env:
07:49:54   pythonLocation: /opt/hostedtoolcache/Python/3.11.18/x64
07:49:54   PKG_CONFIG_PATH: /opt/hostedtoolcache/Python/3.11.18/x64/lib/pkgconfig
07:49:54   Python_ROOT_DIR: /opt/hostedtoolcache/Python/3.11.18/x64
07:49:54   Python2_ROOT_DIR: /opt/hostedtoolcache/Python/3.11.18/x64
07:49:54   Python3_ROOT_DIR: /opt/hostedtoolcache/Python/3.11.18/x64
07:49:54   LD_LIBRARY_PATH: /opt/hostedtoolcache/Python/3.11.18/x64/lib
07:49:54 ##[endgroup]
07:49:54 files: core.js, animals.js, effects.js, people.js, places.js, things.js
07:49:54 items: bg 21, who 8, animal 15, thing 79, fx 29
07:49:54 bg: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave
07:49:54 who: man woman boy girl dada dadi king farmer
07:49:54 animal: cow dog cat crow peacock parrot elephant monkey snake fish tiger butterfly frog goat turtle
07:49:54 thing: diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money_bag chest kite dhol ball bag umbrella ladder key scroll crown sword shield well basket mango thal
07:49:54 fx: rain snow fireflies leaves bubbles confetti smoke fire sparkle burst ripples speed ray arrow mark tag say think zoom split bars count timeline ring cross zzz notes hearts dim
07:49:54 [library] 152 items loaded
07:49:54 prompt grows by 1464 characters
07:50:29 draw calls tested: 257
07:50:29 sample scene passes the scene test
07:50:29 sample scene audit: clean
07:50:29 picture review sheet renders
07:50:29 finished page rendered
07:50:29 FAILURES: 1
07:50:29 - A.fx("burst",{p:p}): Error: draws nothing
07:50:29 ##[error]Process completed with exit code 1.
~~~
