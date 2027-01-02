# Run #0024: Auto Reels with Code Video Shorts: SUCCESS

- Title: Code reels: test run after the fixes (no posting)
- Trigger: push (event push, by hacker-sk)
- Started: 27 Dec 2026 08:42 IST, took 78m 38s
- Branch / commit: main / c4e16f0
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52048990400 (run number 20, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (78m 34s, runner: GitHub Actions 1000001255)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (6s)
- ✅ Run actions/checkout@v4 (3s)
- ✅ Run actions/setup-python@v5 (0s)
- ✅ Run actions/setup-node@v4 (5s)
- ✅ Install the test browser and Three.js (37s)
- ✅ Check the models, then write the reel package (free text models) (77m 33s)
- ✅ Keep the package (1s)
- ✅ Send the package to code-video-shorts (starts Make Reel) (2s)
- ⏭️ Remember the topic (0s)
- ✅ Post Run actions/setup-node@v4 (1s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- warning: Not posting: the reviewer's average score is 3.2, below 6. The video is still rendered.
- warning: Sending the reel without a full picture review: only 6 of 10 scenes were reviewed
- warning: reel held back, only 6 of 10 scenes were reviewed

## Artifacts
- code-reel-package (60867 bytes)

## Error lines (last 40)
~~~
01_make.log:679: 03:25:21 [chain] rejected: nvidia/nemotron-3.5-super-vl-120b-a12b: SyntaxError: Invalid or unexpected token
01_make.log:683: 03:32:36 [studio] scene 1 failed the test | Error: unknown bg "nursery_room". Use one of: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave 
01_make.log:684: 03:32:36 [studio] scene 2 failed the test | Error: unknown bg "nursery_room". Use one of: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave 
01_make.log:685: 03:32:36 [studio] scene 3 failed the test | Error: unknown bg "city_night". Use one of: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave so
01_make.log:686: 03:32:36 [chain] rejected: nvidia/nemotron-3.5-super-vl-120b-a12b: every scene failed to run: Error: unknown bg "nursery_room". Use one of: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave sodala
01_make.log:726: 04:08:30 [studio] scene 8 failed the test | SyntaxError: Unexpected token ')'
~~~

Debug files: see files.md in this folder
