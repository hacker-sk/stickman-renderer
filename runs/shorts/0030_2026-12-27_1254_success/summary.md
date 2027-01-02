# Run #0030: Hindi Shorts: SUCCESS

- Title: New reel: sheep, dog and fox, emotional value trap (Flow Cloud, story…
- Trigger: push (event push, by hacker-sk)
- Started: 27 Dec 2026 12:54 IST, took 134m 59s
- Branch / commit: main / 3316104
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52074732562 (run number 147, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### prepare: success (2m 19s, runner: GitHub Actions 1000001266)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Check the package (0s)
- ✅ Check the package (narration must be Devanagari) (0s)
- ✅ Run actions/setup-python@v5 (6s)
- ✅ Gemini paid images (package key image_mode gemini_paid) (0s)
- ✅ Image mode (package key image_mode, qwen by default) (0s)
- ✅ Cache ffmpeg (2s)
- ✅ Install ffmpeg (0s)
- ✅ Install Python packages (54s)
- ✅ Cache Whisper and alignment models (10s)
- ✅ Prepare voice and forced-alignment word timing (58s)
- ⏭️ Get rclone (Gemini queue on Drive) (0s)
- ⏭️ Restore the saved voice and word timing (Gemini ready run) (0s)
- ✅ Upload prepared voice, word timing and tagged prompts (1s)
- ⏭️ Gemini paid images (make now / submit the batch) (0s)
- ⏭️ Upload the Gemini pictures (now mode) (0s)
- ⏭️ Upload the Gemini paid API debug files (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Cache ffmpeg (0s)
- ✅ Post Run actions/setup-python@v5 (1s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

### Flow Cloud (GitHub VM): success (128m 18s, runner: GitHub Actions 1000001267)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Get the tagged prompts (1s)
- ✅ Flow settings from the package (key flow_cloud) (0s)
- ✅ Run actions/setup-node@v4 (5s)
- ✅ Cache the Camoufox browser download (12s)
- ⏭️ Download ZAPI Flow extension (0s)
- ✅ Install Flow dependencies (1m 44s)
- ✅ Restore saved Flow Cloud session (1s)
- ✅ Check that a saved Flow Cloud login session exists (0s)
- ✅ Restore saved Flow Cloud browser history (0s)
- ✅ Make sure the browser profile folders exist (0s)
- ✅ Route the browser through my phone (Tailscale exit node) (21s)
- ✅ Get rclone (for the Google Drive upload) (1s)
- ✅ Drive folder name for this run (0s)
- ✅ Run Flow Cloud, direct engine, pass 1 (typed prompts, batches, pauses, one Flow tab) (125m 31s)
- ✅ Put the batch images together (0s)
- ✅ Check which scenes are still missing (0s)
- ⏭️ Set the pass 1 pictures aside for pass 2 (0s)
- ⏭️ Run Flow Cloud, direct engine, pass 2 (fresh browser, only the missing scenes) (0s)
- ⏭️ Put the pass 2 batch images together (0s)
- ⏭️ Put the pass 2 images together with the pass 1 images (0s)
- ⏭️ Run Flow Cloud batch (extension engine, fresh session after every block) (0s)
- ✅ Upload the images to Google Drive (and check the copy) (5s)
- ✅ Save refreshed Flow Cloud session (1s)
- ✅ Save Flow Cloud browser history (1s)
- ✅ Upload Flow images (2s)
- ✅ Upload Flow debug files (2s)
- ✅ Post Cache the Camoufox browser download (1s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-node@v4, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- warning: Library guard: no Library for package key 2e080c09 on the page - creating it now, before any prompt is typed

### Flow Laptop (home laptop): skipped (0s, runner: -)

### make: success (4m 11s, runner: GitHub Actions 1000001274)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (6s)
- ✅ Run actions/setup-python@v5 (6s)
- ✅ Cache ffmpeg (2s)
- ✅ Cache font packages (0s)
- ✅ Install ffmpeg and fonts (5s)
- ✅ Install Python packages (1m 5s)
- ✅ Cache Whisper and alignment models (10s)
- ✅ Get the prepared voice, word timing and tags (0s)
- ✅ Get Flow images from Google Drive (4s)
- ✅ Get Flow images (artifact) (1s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Check the image keys (names only, never the values) (0s)
- ✅ Image mode and Flow status (0s)
- ✅ Make the video and publish it (2m 18s)
- ✅ Collect the debug files (JPEG, each picture once) (0s)
- ✅ Upload the debug sheets (reference sheets and the package) (1s)
- ✅ Upload the debug scenes (scene pictures and sent texts) (0s)
- ✅ Keep a copy as a release (7s)
- ⏭️ Save topic history (0s)
- ✅ Post Cache Whisper and alignment models (1s)
- ✅ Post Cache font packages (0s)
- ✅ Post Cache ffmpeg (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- run-debug-sheets (22255 bytes)
- flow-debug (45521966 bytes)
- flow-images (34030132 bytes)
- flow-prep (3692554 bytes)

## Error lines (last 40)
~~~
02_flow-cloud-github-vm.part01.log:148: 07:26:49 except Exception:
02_flow-cloud-github-vm.part01.log:156: 07:26:49     except Exception:
~~~

Debug files: see files.md in this folder
