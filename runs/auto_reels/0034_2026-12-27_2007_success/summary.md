# Run #0034: Auto Reels (other accounts): SUCCESS

- Title: Auto reels: test run 9 (renders one reel, never posts)
- Trigger: push (event push, by hacker-sk)
- Started: 27 Dec 2026 20:07 IST, took 27m 47s
- Branch / commit: main / 95cbf64
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52123915541 (run number 15, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (27m 44s, runner: GitHub Actions 1000001289)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (6s)
- ⏭️ Check the Zernio key (0s)
- ⏭️ Get the Zernio poster (0s)
- ✅ Run actions/setup-python@v5 (5s)
- ✅ Cache Whisper and alignment models (10s)
- ✅ Install ffmpeg, fonts and Python packages (1m 6s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Start the debug recorder (0s)
- ✅ Write the package (free text models) (23m 27s)
- ✅ Voice and word timing (49s)
- ✅ Paid Gemini images (only when image_mode is gemini_paid) (0s)
- ✅ Make the video (1m 51s)
- ✅ Keep the video (3s)
- ⏭️ Run actions/setup-node@v4 (0s)
- ⏭️ Post through Zernio to every connected account (0s)
- ⏭️ Remember the topic (0s)
- ✅ Build the debug summary (0s)
- ✅ Keep the debug files (1s)
- ✅ Post Cache Whisper and alignment models (1s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- auto-reel (24477922 bytes)
- auto-reel-debug-15-1 (13791532 bytes)

Debug files: see files.md in this folder
