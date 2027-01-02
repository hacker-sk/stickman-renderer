# Run #0154: Story Reels: SUCCESS

- Title: Story Reels
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 02 Jan 2027 17:01 IST, took 21m 40s
- Branch / commit: main / 237fee8
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/53291291100 (run number 30, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### make: success (21m 35s, runner: GitHub Actions 1000002663)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Check the Zernio key (0s)
- ✅ Get the Zernio poster (2s)
- ✅ Run actions/setup-python@v5 (7s)
- ✅ Cache Whisper and alignment models (11s)
- ✅ Install ffmpeg, fonts and Python packages (3m 2s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Start the debug recorder (0s)
- ✅ Write the package (free text models) (12m 10s)
- ✅ Voice and word timing (1m 6s)
- ✅ Paid Gemini images (only when image_mode is gemini_paid) (0s)
- ✅ Make the video (4m 30s)
- ✅ Keep the video (2s)
- ✅ Run actions/setup-node@v4 (5s)
- ✅ Post through Zernio to every connected account (3s)
- ✅ Remember the story (2s)
- ✅ Build the debug summary (1s)
- ✅ Keep the debug files (2s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Get the Zernio poster (0s)
- ✅ Post Run actions/checkout@v4 (1s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-node@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- story-reel-debug-30-1 (16731152 bytes)
- story-reel (19087022 bytes)

## Error lines (last 40)
~~~
01_make.part01.log:945: 11:48:19 [render] image 1: cloudflare failed (1/2): Cloudflare HTTP 400: {"errors":[{"message":"AiError: AiError: Your output has been flagged. Please choose another prompt / input image combination (7a1bcf92-b7e
01_make.part01.log:966: 11:48:25 [render] image 1: cloudflare failed (2/2): Cloudflare HTTP 400: {"errors":[{"message":"AiError: AiError: Your output has been flagged. Please choose another prompt / input image combination (a423aa4f-783
~~~

Debug files: see files.md in this folder
