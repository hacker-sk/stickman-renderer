# Run #0023: Auto Reels with Code Video Shorts: SUCCESS

- Title: Auto Reels with Code Video Shorts
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 27 Dec 2026 06:04 IST, took 50m 27s
- Branch / commit: main / 3e07b8c
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52032258197 (run number 19, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (50m 23s, runner: GitHub Actions 1000001249)
- ✅ Set up job (0s)
- ✅ Run actions/checkout@v4 (4s)
- ✅ Run actions/checkout@v4 (3s)
- ✅ Run actions/setup-python@v5 (0s)
- ✅ Run actions/setup-node@v4 (3s)
- ✅ Install the test browser and Three.js (25s)
- ✅ Check the models, then write the reel package (free text models) (49m 39s)
- ✅ Keep the package (0s)
- ✅ Send the package to code-video-shorts (starts Make Reel) (2s)
- ✅ Remember the topic (2s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- warning: Sending the reel without a full picture review: only 6 of 9 scenes were reviewed
- warning: reel held back, only 6 of 9 scenes were reviewed

## Artifacts
- code-reel-package (58226 bytes)

## Error lines (last 40)
~~~
01_make.log:677: 00:52:39 [studio] scene 4 failed the test | Error: unknown bg "room_interior". Use one of: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave
01_make.log:678: 00:52:39 [studio] scene 5 failed the test | SyntaxError: Unexpected token ')'
01_make.log:679: 00:52:39 [studio] scene 6 failed the test | Error: unknown bg "room_interior". Use one of: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave
01_make.log:685: 01:01:20 [studio] scene 7 failed the test | SyntaxError: Unexpected token ')'
01_make.log:686: 01:01:20 [studio] scene 9 failed the test | SyntaxError: Unexpected token ')'
01_make.log:709: 01:08:04 [studio] scene 1 failed the test | SyntaxError: Unexpected token ')'
01_make.log:715: 01:14:45 [studio] scene 7 failed the test | SyntaxError: Unexpected token ')'
~~~

Debug files: see files.md in this folder
