# Run #0153: Stock Video: SUCCESS

- Title: Start Stock Video run
- Trigger: push (event push, by hacker-sk)
- Started: 02 Jan 2027 15:14 IST, took 70m 42s
- Branch / commit: main / 07ce0e2
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/53280095308 (run number 11, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (70m 37s, runner: GitHub Actions 1000002643)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/setup-python@v5 (8s)
- ✅ Run actions/cache@v4 (3s)
- ✅ Run actions/cache@v4 (1s)
- ✅ Install ffmpeg and fonts (2s)
- ✅ Install Python packages (1m 1s)
- ✅ Run actions/cache@v4 (11s)
- ✅ Make the video (68m 47s)
- ✅ Run actions/upload-artifact@v4 (2s)
- ✅ Keep a copy as a release (5s)
- ✅ Save the short report and the run log in the repo (6s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/cache@v4 (0s)
- ✅ Post Run actions/setup-python@v5 (1s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- stock-video (48450009 bytes)

## Error lines (last 40)
~~~
01_make.part01.log:725: 09:45:48 [stock] [  0:01.3] warning: sound openverse: 429 Client Error: Too Many Requests for url: https://api.openverse.org/v1/audio/?q=crickets+chirping+awkward&page_size=10
01_make.part01.log:1053: 09:54:22 [stock] [  8:35.2] warning: humor_api: 402 Client Error: Payment Required for url: https://api.humorapi.com/memes/search?api-key=***&keywords=Homer+Simpson+bushes+retreat+gif&number=4
01_make.part01.log:1081: 09:54:55 [stock] [  9:08.3] warning: openverse: 429 Client Error: Too Many Requests for url: https://api.openverse.org/v1/images/?q=old+museum+skeleton&page_size=5
01_make.part02.log:843: 10:18:24 [stock] [ 32:37.6] warning: coverr: 403 Client Error: Forbidden for url: https://api.coverr.co/videos?query=smartphone+green+screen&page_size=4&urls=true
~~~

Debug files: see files.md in this folder
