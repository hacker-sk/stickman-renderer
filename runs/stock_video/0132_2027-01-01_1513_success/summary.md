# Run #0132: Stock Video: SUCCESS

- Title: Stock Video: v5 end-to-end test package
- Trigger: push (event push, by hacker-sk)
- Started: 01 Jan 2027 15:13 IST, took 9m 33s
- Branch / commit: main / 2463890
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/53120967290 (run number 7, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (9m 28s, runner: GitHub Actions 1000002377)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/setup-python@v5 (5s)
- ✅ Run actions/cache@v4 (2s)
- ✅ Run actions/cache@v4 (0s)
- ✅ Install ffmpeg and fonts (3s)
- ✅ Install Python packages (1m 12s)
- ✅ Run actions/cache@v4 (9s)
- ✅ Make the video (7m 25s)
- ✅ Run actions/upload-artifact@v4 (1s)
- ✅ Keep a copy as a release (15s)
- ✅ Save the short report in the repo (8s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/setup-python@v5 (1s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- stock-video (13654853 bytes)

## Error lines (last 40)
~~~
01_make.log:719: 09:45:29 [stock] warning: met: 410 Client Error: Gone for url: https://collectionapi.metmuseum.org/public/collection/v1/search?q=ocean+waves+aerial&hasImages=true
01_make.log:720: 09:45:39 [stock] warning: met: 410 Client Error: Gone for url: https://collectionapi.metmuseum.org/public/collection/v1/search?q=ocean+waves&hasImages=true
01_make.log:722: 09:47:15 [stock] warning: met: 410 Client Error: Gone for url: https://collectionapi.metmuseum.org/public/collection/v1/search?q=horse+rider+painting&hasImages=true
01_make.log:723: 09:47:16 [stock] warning: met: 410 Client Error: Gone for url: https://collectionapi.metmuseum.org/public/collection/v1/search?q=horse+painting&hasImages=true
01_make.log:725: 09:47:28 [stock] warning: met: 410 Client Error: Gone for url: https://collectionapi.metmuseum.org/public/collection/v1/search?q=clock+ticking+close+up&hasImages=true
01_make.log:726: 09:48:24 [stock] warning: met: 410 Client Error: Gone for url: https://collectionapi.metmuseum.org/public/collection/v1/search?q=old+clock&hasImages=true
01_make.log:728: 09:50:21 [stock] warning: met: 410 Client Error: Gone for url: https://collectionapi.metmuseum.org/public/collection/v1/search?q=running+late+panic&hasImages=true
01_make.log:729: 09:50:27 [stock] warning: met: 410 Client Error: Gone for url: https://collectionapi.metmuseum.org/public/collection/v1/search?q=panic&hasImages=true
~~~

Debug files: see files.md in this folder
