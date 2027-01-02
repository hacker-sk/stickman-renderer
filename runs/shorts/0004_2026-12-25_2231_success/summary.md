# Run #0004: Hindi Shorts: SUCCESS

- Title: New reel: cobra and hen story (Flow Cloud, chibi-glow)
- Trigger: push (event push, by hacker-sk)
- Started: 25 Dec 2026 22:31 IST, took 239m 26s
- Branch / commit: main / af2c291
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/51818688473 (run number 146, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### prepare: success (2m 19s, runner: GitHub Actions 1000001181)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (6s)
- ✅ Check the package (0s)
- ✅ Check the package (narration must be Devanagari) (0s)
- ✅ Run actions/setup-python@v5 (14s)
- ✅ Gemini paid images (package key image_mode gemini_paid) (0s)
- ✅ Image mode (package key image_mode, qwen by default) (0s)
- ✅ Cache ffmpeg (4s)
- ✅ Install ffmpeg (0s)
- ✅ Install Python packages (47s)
- ✅ Cache Whisper and alignment models (16s)
- ✅ Prepare voice and forced-alignment word timing (43s)
- ⏭️ Get rclone (Gemini queue on Drive) (0s)
- ⏭️ Restore the saved voice and word timing (Gemini ready run) (0s)
- ✅ Upload prepared voice, word timing and tagged prompts (2s)
- ⏭️ Gemini paid images (make now / submit the batch) (0s)
- ⏭️ Upload the Gemini pictures (now mode) (0s)
- ⏭️ Upload the Gemini paid API debug files (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Cache ffmpeg (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

### Flow Cloud (GitHub VM): success (232m 44s, runner: GitHub Actions 1000001182)
- ✅ Set up job (4s)
- ✅ Run actions/checkout@v4 (7s)
- ✅ Get the tagged prompts (3s)
- ✅ Flow settings from the package (key flow_cloud) (0s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Cache the Camoufox browser download (20s)
- ⏭️ Download ZAPI Flow extension (0s)
- ✅ Install Flow dependencies (1m 48s)
- ✅ Restore saved Flow Cloud session (2s)
- ✅ Check that a saved Flow Cloud login session exists (0s)
- ✅ Restore saved Flow Cloud browser history (1s)
- ✅ Make sure the browser profile folders exist (0s)
- ✅ Route the browser through my phone (Tailscale exit node) (19s)
- ✅ Get rclone (for the Google Drive upload) (1s)
- ✅ Drive folder name for this run (0s)
- ✅ Run Flow Cloud, direct engine, pass 1 (typed prompts, batches, pauses, one Flow tab) (192m 40s)
- ✅ Put the batch images together (1s)
- ✅ Check which scenes are still missing (0s)
- ✅ Set the pass 1 pictures aside for pass 2 (0s)
- ✅ Run Flow Cloud, direct engine, pass 2 (fresh browser, only the missing scenes) (36m 1s)
- ✅ Put the pass 2 batch images together (0s)
- ✅ Put the pass 2 images together with the pass 1 images (1s)
- ⏭️ Run Flow Cloud batch (extension engine, fresh session after every block) (0s)
- ✅ Upload the images to Google Drive (and check the copy) (58s)
- ✅ Save refreshed Flow Cloud session (2s)
- ✅ Save Flow Cloud browser history (1s)
- ✅ Upload Flow images (3s)
- ✅ Upload Flow debug files (3s)
- ✅ Post Cache the Camoufox browser download (0s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-node@v4, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- warning: Library guard: no Library for package key be127590 on the page - creating it now, before any prompt is typed
- warning: Flow block retry 2 of 5: waiting 157 s on the same Flow page, then trying again (no reload)
- warning: 'unusual activity' 2 of 3 in a row
- warning: prompt=3 of 5 | scene=- | attempt_of_this_prompt=2 | seconds_since_typing_started=143 | block_retries_used=1 of 5 | seconds_left_in_batch=3256
- warning: Flow shows 'We noticed some unusual activity' at prompt 3
- warning: Flow block retry 1 of 5: waiting 124 s on the same Flow page, then trying again (no reload)
- warning: 'unusual activity' 1 of 3 in a row
- warning: prompt=3 of 5 | scene=- | attempt_of_this_prompt=1 | seconds_since_typing_started=216 | block_retries_used=0 of 5 | seconds_left_in_batch=3525
- warning: Flow shows 'We noticed some unusual activity' at prompt 3
- warning: Image ledger: the history could not be copied to Google Drive (timeout)
- warning: Library guard: no Library for package key be127590 on the page - creating it now, before any prompt is typed

### Flow Laptop (home laptop): skipped (0s, runner: -)

### make: success (4m 14s, runner: GitHub Actions 1000001188)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/setup-python@v5 (8s)
- ✅ Cache ffmpeg (2s)
- ✅ Cache font packages (1s)
- ✅ Install ffmpeg and fonts (4s)
- ✅ Install Python packages (52s)
- ✅ Cache Whisper and alignment models (8s)
- ✅ Get the prepared voice, word timing and tags (1s)
- ✅ Get Flow images from Google Drive (6s)
- ✅ Get Flow images (artifact) (2s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Check the image keys (names only, never the values) (0s)
- ✅ Image mode and Flow status (0s)
- ✅ Make the video and publish it (2m 19s)
- ✅ Collect the debug files (JPEG, each picture once) (0s)
- ✅ Upload the debug sheets (reference sheets and the package) (1s)
- ✅ Upload the debug scenes (scene pictures and sent texts) (0s)
- ✅ Keep a copy as a release (18s)
- ⏭️ Save topic history (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Cache font packages (0s)
- ✅ Post Cache ffmpeg (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

## Artifacts
- flow-debug (19491742 bytes)
- flow-images (48228854 bytes)
- run-debug-sheets (36810 bytes)
- flow-prep (3237946 bytes)

## Error lines (last 40)
~~~
02_flow-cloud-github-vm.part01.log:187: 17:04:40 except Exception:
02_flow-cloud-github-vm.part01.log:195: 17:04:40     except Exception:
~~~

Debug files: see files.md in this folder
