# Run #0066: Story Reels: SUCCESS

- Title: Story Reels
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 29 Dec 2026 13:01 IST, took 22m 37s
- Branch / commit: main / dbb43d9
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52473499191 (run number 8, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (22m 33s, runner: GitHub Actions 1000001565)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Check the Zernio key (0s)
- ✅ Get the Zernio poster (1s)
- ✅ Run actions/setup-python@v5 (8s)
- ✅ Cache Whisper and alignment models (7s)
- ✅ Install ffmpeg, fonts and Python packages (1m 18s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Start the debug recorder (0s)
- ✅ Write the package (free text models) (18m 31s)
- ✅ Voice and word timing (40s)
- ✅ Paid Gemini images (only when image_mode is gemini_paid) (0s)
- ✅ Make the video (1m 24s)
- ✅ Keep the video (2s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Post through Zernio to every connected account (3s)
- ✅ Remember the story (2s)
- ✅ Build the debug summary (0s)
- ✅ Keep the debug files (2s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Get the Zernio poster (0s)
- ✅ Post Run actions/checkout@v4 (1s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- story-reel-debug-8-1 (11563074 bytes)
- story-reel (13678804 bytes)

Debug files: see files.md in this folder
