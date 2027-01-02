# Run #0055: Auto Reels (other accounts): SUCCESS

- Title: Auto Reels (other accounts)
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 28 Dec 2026 23:31 IST, took 20m 24s
- Branch / commit: main / ba6b9e4
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52353511936 (run number 22, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (20m 18s, runner: GitHub Actions 1000001417)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Check the Zernio key (0s)
- ✅ Get the Zernio poster (2s)
- ✅ Run actions/setup-python@v5 (9s)
- ✅ Cache Whisper and alignment models (11s)
- ✅ Install ffmpeg, fonts and Python packages (1m 17s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Start the debug recorder (0s)
- ✅ Write the package (free text models) (15m 56s)
- ✅ Voice and word timing (42s)
- ✅ Paid Gemini images (only when image_mode is gemini_paid) (0s)
- ✅ Make the video (1m 30s)
- ✅ Keep the video (3s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Post through Zernio to every connected account (6s)
- ✅ Remember the topic (2s)
- ✅ Build the debug summary (0s)
- ✅ Keep the debug files (2s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Run actions/setup-python@v5 (1s)
- ✅ Post Get the Zernio poster (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- auto-reel-debug-22-1 (10878426 bytes)
- auto-reel (15174777 bytes)

Debug files: see files.md in this folder
