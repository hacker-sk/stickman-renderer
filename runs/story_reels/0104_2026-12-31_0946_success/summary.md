# Run #0104: Story Reels: SUCCESS

- Title: Story Reels
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 31 Dec 2026 09:46 IST, took 19m 4s
- Branch / commit: main / c038c4b
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52899949682 (run number 18, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (18m 59s, runner: GitHub Actions 1000002053)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (6s)
- ✅ Check the Zernio key (0s)
- ✅ Get the Zernio poster (1s)
- ✅ Run actions/setup-python@v5 (6s)
- ✅ Cache Whisper and alignment models (9s)
- ✅ Install ffmpeg, fonts and Python packages (1m 22s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Start the debug recorder (0s)
- ✅ Write the package (free text models) (14m 59s)
- ✅ Voice and word timing (33s)
- ✅ Paid Gemini images (only when image_mode is gemini_paid) (0s)
- ✅ Make the video (1m 26s)
- ✅ Keep the video (1s)
- ✅ Run actions/setup-node@v4 (5s)
- ✅ Post through Zernio to every connected account (3s)
- ✅ Remember the story (2s)
- ✅ Build the debug summary (0s)
- ✅ Keep the debug files (1s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Run actions/setup-python@v5 (1s)
- ✅ Post Get the Zernio poster (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- story-reel-debug-18-1 (13171320 bytes)
- story-reel (11518040 bytes)

Debug files: see files.md in this folder
