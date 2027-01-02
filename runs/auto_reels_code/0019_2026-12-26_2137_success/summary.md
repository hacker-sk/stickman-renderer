# Run #0019: Auto Reels with Code Video Shorts: SUCCESS

- Title: Auto Reels with Code Video Shorts
- Trigger: manual (event workflow_dispatch, by hacker-sk)
- Started: 26 Dec 2026 21:37 IST, took 96m 39s
- Branch / commit: main / 04cc37e
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/51972803294 (run number 17, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (96m 33s, runner: GitHub Actions 1000001227)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/checkout@v4 (3s)
- ✅ Run actions/setup-python@v5 (0s)
- ✅ Run actions/setup-node@v4 (5s)
- ✅ Install the test browser and Three.js (1m 26s)
- ✅ Check the models, then write the reel package (free text models) (94m 45s)
- ✅ Keep the package (1s)
- ✅ Send the package to code-video-shorts (starts Make Reel) (2s)
- ⏭️ Remember the topic (0s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (1s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- warning: reel held back, only 0 of 9 scenes were reviewed
- warning: step-by-step path failed, trying the few-large-requests path | Too many scenes failed (4 of 9)
- warning: picture review skipped for 5 of 5 scenes

## Artifacts
- code-reel-package (55614 bytes)

## Error lines (last 40)
~~~
01_make.log:683: 16:38:53 [studio] scene 4 failed the test | ReferenceError: T is not defined
01_make.log:684: 16:38:53 [studio] scene 5 failed the test | ReferenceError: T is not defined
01_make.log:685: 16:38:53 [studio] scene 6 failed the test | ReferenceError: T is not defined
01_make.log:697: 16:56:52 [studio] scene 8 failed the test | SyntaxError: Unexpected token ')'
01_make.log:698: 16:56:52 [studio] scene 9 failed the test | SyntaxError: Unexpected token ')'
01_make.log:712: 17:11:46 [studio] scene 4 failed the test | TypeError: T.lerp is not a function
01_make.log:713: 17:11:46 [studio] scene 6 failed the test | TypeError: T.lerp is not a function
01_make.log:720: 17:21:28 [chain] rejected: nvidia/nemotron-3.5-super-vl-120b-a12b: ReferenceError: drawTreco is not defined
~~~

Debug files: see files.md in this folder
