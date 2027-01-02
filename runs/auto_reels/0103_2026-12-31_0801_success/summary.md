# Run #0103: Auto Reels (other accounts): SUCCESS

- Title: Auto Reels (other accounts)
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 31 Dec 2026 08:01 IST, took 11m 51s
- Branch / commit: main / a0ca9ef
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52886911004 (run number 36, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (11m 47s, runner: GitHub Actions 1000002035)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (6s)
- ✅ Check the Zernio key (0s)
- ✅ Get the Zernio poster (1s)
- ✅ Run actions/setup-python@v5 (7s)
- ✅ Cache Whisper and alignment models (10s)
- ✅ Install ffmpeg, fonts and Python packages (1m 11s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Start the debug recorder (0s)
- ✅ Write the package (free text models) (7m 37s)
- ✅ Voice and word timing (28s)
- ✅ Paid Gemini images (only when image_mode is gemini_paid) (0s)
- ✅ Make the video (1m 46s)
- ✅ Keep the video (2s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Post through Zernio to every connected account (4s)
- ✅ Remember the topic (2s)
- ✅ Build the debug summary (1s)
- ✅ Keep the debug files (1s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Get the Zernio poster (1s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- auto-reel-debug-36-1 (10410045 bytes)
- auto-reel (14838578 bytes)

Debug files: see files.md in this folder
