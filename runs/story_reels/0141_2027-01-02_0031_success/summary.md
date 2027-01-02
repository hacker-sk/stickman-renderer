# Run #0141: Story Reels: SUCCESS

- Title: Story Reels
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 02 Jan 2027 00:31 IST, took 15m 20s
- Branch / commit: main / a4ce486
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/53184677388 (run number 27, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (15m 15s, runner: GitHub Actions 1000002481)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Check the Zernio key (0s)
- ✅ Get the Zernio poster (1s)
- ✅ Run actions/setup-python@v5 (7s)
- ✅ Cache Whisper and alignment models (10s)
- ✅ Install ffmpeg, fonts and Python packages (1m 0s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Start the debug recorder (0s)
- ✅ Write the package (free text models) (11m 29s)
- ✅ Voice and word timing (42s)
- ✅ Paid Gemini images (only when image_mode is gemini_paid) (0s)
- ✅ Make the video (1m 23s)
- ✅ Keep the video (2s)
- ✅ Run actions/setup-node@v4 (3s)
- ✅ Post through Zernio to every connected account (5s)
- ✅ Remember the story (1s)
- ✅ Build the debug summary (1s)
- ✅ Keep the debug files (1s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Run actions/setup-python@v5 (1s)
- ✅ Post Get the Zernio poster (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- story-reel-debug-27-1 (14007922 bytes)
- story-reel (17190352 bytes)

Debug files: see files.md in this folder
