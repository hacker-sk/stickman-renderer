# Run #0116: Stock Video: SUCCESS

- Title: Stock Video v3: no BGM, no glitch, scored footage choice, headline ca…
- Trigger: push (event push, by hacker-sk)
- Started: 31 Dec 2026 23:21 IST, took 6m 16s
- Branch / commit: main / 4bbd264
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/53011828258 (run number 5, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (6m 11s, runner: GitHub Actions 1000002200)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/setup-python@v5 (12s)
- ✅ Run actions/cache@v4 (4s)
- ✅ Run actions/cache@v4 (3s)
- ✅ Install ffmpeg and fonts (10s)
- ✅ Install Python packages (57s)
- ✅ Run actions/cache@v4 (15s)
- ✅ Make the video (4m 5s)
- ✅ Run actions/upload-artifact@v4 (2s)
- ✅ Keep a copy as a release (4s)
- ✅ Save the short report in the repo (7s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- stock-video (5294766 bytes)

## Error lines (last 40)
~~~
01_make.log:783: 17:55:40 [stock] warning: openverse: 429 Client Error: Too Many Requests for url: https://api.openverse.org/v1/images/?q=tired+man+waking+up+in+bed&page_size=5
01_make.log:784: 17:55:53 [stock] warning: openverse: 429 Client Error: Too Many Requests for url: https://api.openverse.org/v1/images/?q=sleepy+person+alarm+clock+morning&page_size=5
01_make.log:785: 17:56:01 [stock] warning: openverse: 429 Client Error: Too Many Requests for url: https://api.openverse.org/v1/images/?q=confused+man+face&page_size=5
01_make.log:787: 17:56:55 [stock] warning: openverse: 429 Client Error: Too Many Requests for url: https://api.openverse.org/v1/images/?q=busy+stressed+man+at+desk&page_size=5
01_make.log:788: 17:57:08 [stock] warning: openverse: 429 Client Error: Too Many Requests for url: https://api.openverse.org/v1/images/?q=student+looking+at+phone+while+studying&page_size=5
~~~

Debug files: see files.md in this folder
