# Run #0008: Auto Reels with Code Video Shorts: SUCCESS

- Title: Code reels: test run for the large-request OpenRouter pipeline
- Trigger: push (event push, by hacker-sk)
- Started: 26 Dec 2026 12:56 IST, took 38m 41s
- Branch / commit: main / 6c43555
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/51915378642 (run number 14, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (38m 37s, runner: GitHub Actions 1000001198)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (7s)
- ✅ Run actions/checkout@v4 (3s)
- ✅ Run actions/setup-python@v5 (0s)
- ✅ Run actions/setup-node@v4 (3s)
- ✅ Install the test browser and Three.js (44s)
- ✅ Check the models, then write the reel package (free text models) (37m 32s)
- ✅ Keep the package (1s)
- ✅ Send the package to code-video-shorts (starts Make Reel) (1s)
- ⏭️ Remember the topic (0s)
- ✅ Post Run actions/setup-node@v4 (1s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- warning: step-by-step path failed, trying the few-large-requests path | Too many scenes failed (6 of 12)
- warning: picture review skipped for 6 of 6 scenes

## Artifacts
- code-reel-package (18968 bytes)

## Error lines (last 40)
~~~
01_make.log:735: 07:41:23 [studio] scene 4 failed the test | ReferenceError: T is not defined
01_make.log:736: 07:41:23 [studio] scene 5 failed the test | ReferenceError: T is not defined
01_make.log:737: 07:41:23 [studio] scene 6 failed the test | ReferenceError: T is not defined
01_make.log:745: 07:44:27 [studio] scene 7 failed the test | TypeError: H.hills is not a function
01_make.log:752: 07:51:24 [studio] scene 10 failed the test | TypeError: T.clamp is not a function
~~~

Debug files: see files.md in this folder
