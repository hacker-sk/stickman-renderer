# Run #0160: Stock Video: SUCCESS

- Title: Stock Video: 10s test with footage and 2 Flow pictures
- Trigger: push (event push, by hacker-sk)
- Started: 02 Jan 2027 23:18 IST, took 18m 21s
- Branch / commit: main / 3244e06
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/53334417918 (run number 12, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### prepare: success (10s, runner: GitHub Actions 1000002733)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ List the pictures for Flow Cloud (0s)
- ✅ Run actions/upload-artifact@v4 (1s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

### Flow Cloud (GitHub VM): success (9m 40s, runner: GitHub Actions 1000002734)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/download-artifact@v4 (1s)
- ✅ Flow settings from the package (key flow_cloud) (0s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Run actions/cache@v4 (15s)
- ✅ Install Flow dependencies (1m 20s)
- ✅ Run actions/cache/restore@v4 (1s)
- ✅ Check that a saved Flow Cloud login session exists (0s)
- ✅ Run actions/cache/restore@v4 (1s)
- ✅ Run mkdir -p flow-batch/profile/Default flow-batch/home flow-batch/camoufox-profile (0s)
- ✅ Route the browser through my phone (Tailscale exit node) (19s)
- ✅ Flow Cloud, pass 1 (7m 25s)
- ✅ Put the batch images together (0s)
- ✅ Check which pictures are still missing (0s)
- ⏭️ Flow Cloud, pass 2 (fresh browser, only the missing pictures) (0s)
- ⏭️ Put the pass 2 batch images together (0s)
- ⏭️ Put the pass 2 pictures together with pass 1 (0s)
- ✅ Run actions/cache/save@v4 (2s)
- ✅ Run actions/cache/save@v4 (0s)
- ✅ Run actions/upload-artifact@v4 (1s)
- ✅ Run actions/upload-artifact@v4 (2s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-node@v4, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- warning: Library guard: no Library for package key dcd82a17 on the page - creating it now, before any prompt is typed

### make: success (8m 20s, runner: GitHub Actions 1000002735)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/setup-python@v5 (6s)
- ✅ Run actions/cache@v4 (2s)
- ✅ Run actions/cache@v4 (0s)
- ✅ Install ffmpeg and fonts (4s)
- ✅ Install Python packages (1m 21s)
- ✅ Run actions/cache@v4 (8s)
- ✅ Get the Flow Cloud pictures (0s)
- ✅ Make the video (6m 19s)
- ✅ Run actions/upload-artifact@v4 (1s)
- ✅ Keep a copy as a release (4s)
- ✅ Save the short report and the run log in the repo (7s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- flow-images (2361406 bytes)
- flow-prep (457 bytes)
- stock-video (1939140 bytes)
- flow-debug (2213228 bytes)

## Error lines (last 40)
~~~
03_make.part01.log:817: 18:02:13 [stock] [  2:10.2] [scenes 2/4 done, 2 left | footage 2/4 searched | about 2 min of scenes left] warning: humor_api: 402 Client Error: Payment Required for url: https://api.humorapi.com/memes/search?api-key=***&keywords=surprised+pikachu+face+meme&number=4
~~~

Debug files: see files.md in this folder
