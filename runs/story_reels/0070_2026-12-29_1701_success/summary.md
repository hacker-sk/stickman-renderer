# Run #0070: Story Reels: SUCCESS

- Title: Story Reels
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 29 Dec 2026 17:01 IST, took 29m 48s
- Branch / commit: main / 578d541
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52511393319 (run number 9, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (29m 43s, runner: GitHub Actions 1000001610)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (7s)
- ✅ Check the Zernio key (0s)
- ✅ Get the Zernio poster (2s)
- ✅ Run actions/setup-python@v5 (8s)
- ✅ Cache Whisper and alignment models (13s)
- ✅ Install ffmpeg, fonts and Python packages (1m 8s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Start the debug recorder (0s)
- ✅ Write the package (free text models) (24m 47s)
- ✅ Voice and word timing (48s)
- ✅ Paid Gemini images (only when image_mode is gemini_paid) (0s)
- ✅ Make the video (2m 7s)
- ✅ Keep the video (3s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Post through Zernio to every connected account (5s)
- ✅ Remember the story (1s)
- ✅ Build the debug summary (1s)
- ✅ Keep the debug files (2s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Get the Zernio poster (1s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- story-reel-debug-9-1 (13646108 bytes)
- story-reel (16829609 bytes)

Debug files: see files.md in this folder
