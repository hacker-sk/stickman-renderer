# Run #0021: Auto Reels with Code Video Shorts: SUCCESS

- Title: Auto Reels with Code Video Shorts
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 27 Dec 2026 02:28 IST, took 81m 52s
- Branch / commit: main / e3840d2
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52007732635 (run number 18, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (81m 48s, runner: GitHub Actions 1000001240)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/checkout@v4 (4s)
- ✅ Run actions/setup-python@v5 (0s)
- ✅ Run actions/setup-node@v4 (3s)
- ✅ Install the test browser and Three.js (27s)
- ✅ Check the models, then write the reel package (free text models) (81m 0s)
- ✅ Keep the package (1s)
- ✅ Send the package to code-video-shorts (starts Make Reel) (2s)
- ✅ Remember the topic (2s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- warning: Sending the reel without a full picture review: only 1 of 10 scenes were reviewed
- warning: reel held back, only 1 of 10 scenes were reviewed
- warning: step-by-step path failed, trying the few-large-requests path | Too many scenes failed (8 of 10)
- warning: picture review skipped for 1 of 2 scenes

## Artifacts
- code-reel-package (55656 bytes)

## Error lines (last 40)
~~~
01_make.log:673: 21:15:14 [chain] rejected: nvidia/nemotron-3.5-super-vl-120b-a12b: SyntaxError: Unexpected token ')'
01_make.log:677: 21:21:25 [studio] scene 1 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:678: 21:21:25 [studio] scene 2 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:679: 21:21:25 [studio] scene 3 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:682: 21:25:27 [studio] scene 1 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:683: 21:25:27 [studio] scene 2 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:684: 21:25:27 [studio] scene 3 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:687: 21:28:53 [studio] scene 1 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:688: 21:28:53 [studio] scene 2 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:689: 21:28:53 [studio] scene 3 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:692: 21:31:53 [studio] scene 1 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:693: 21:31:53 [studio] scene 2 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:694: 21:31:53 [studio] scene 3 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:697: 21:37:38 [studio] scene 1 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:698: 21:37:38 [studio] scene 2 failed the test | SyntaxError: Unexpected token '}'
01_make.log:703: 21:40:59 [studio] scene 5 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:704: 21:40:59 [studio] scene 6 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:707: 21:44:13 [studio] scene 7 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:708: 21:44:13 [studio] scene 8 failed the test | SyntaxError: Function statements require a function name
01_make.log:712: 21:51:30 [studio] scene 7 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:713: 21:51:30 [studio] scene 9 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:716: 21:54:13 [studio] scene 10 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:719: 21:57:07 [studio] scene 10 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:722: 21:59:00 [studio] scene 10 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:725: 22:02:26 [studio] scene 10 failed the test | ReferenceError: silver_hair_filament is not defined
01_make.log:728: 22:05:39 [studio] scene 10 failed the test | ReferenceError: silver_hair_filament is not defined
~~~

Debug files: see files.md in this folder
