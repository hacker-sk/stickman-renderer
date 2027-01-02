# Run #0105: Auto Reels (other accounts): SUCCESS

- Title: Auto Reels (other accounts)
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 31 Dec 2026 12:31 IST, took 10m 18s
- Branch / commit: main / 9d1020f
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52920191677 (run number 37, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (10m 13s, runner: GitHub Actions 1000002079)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Check the Zernio key (0s)
- ✅ Get the Zernio poster (1s)
- ✅ Run actions/setup-python@v5 (5s)
- ✅ Cache Whisper and alignment models (8s)
- ✅ Install ffmpeg, fonts and Python packages (59s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Start the debug recorder (0s)
- ✅ Write the package (free text models) (7m 35s)
- ✅ Voice and word timing (20s)
- ✅ Paid Gemini images (only when image_mode is gemini_paid) (0s)
- ✅ Make the video (44s)
- ✅ Keep the video (1s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Post through Zernio to every connected account (4s)
- ✅ Remember the topic (1s)
- ✅ Build the debug summary (0s)
- ✅ Keep the debug files (2s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Get the Zernio poster (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- auto-reel-debug-37-1 (7232453 bytes)
- auto-reel (9738799 bytes)

Debug files: see files.md in this folder
