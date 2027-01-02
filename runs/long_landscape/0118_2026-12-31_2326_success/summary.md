# Run #0118: Long Landscape Video: SUCCESS

- Title: Update rerun.txt
- Trigger: push (event push, by hacker-sk)
- Started: 31 Dec 2026 23:26 IST, took 92m 27s
- Branch / commit: main / 27c5112
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/53012479248 (run number 70, attempt 1)
- Failed step: none
- Times inside the .log files are UTC

## Jobs and steps

### prepare: success (1m 36s, runner: GitHub Actions 1000002201)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Get the package (0s)
- ✅ Image mode (always Flow Cloud) (0s)
- ✅ Run actions/setup-python@v5 (5s)
- ✅ Cache ffmpeg (3s)
- ✅ Install ffmpeg (0s)
- ✅ Install Python packages (1m 4s)
- ✅ Cache Whisper and alignment models (9s)
- ✅ Restore voice chunks of this package (1s)
- ✅ Prepare voice, timing and Flow prompts (1s)
- ✅ Save voice chunks (1s)
- ✅ Keep the package with the prep files (a continuation run reads it from there) (0s)
- ✅ Upload voice, timing and prompts (2s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Cache ffmpeg (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (1s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

### flow_cloud: success (85m 56s, runner: GitHub Actions 1000002202)
- ✅ Set up job (2s)
- ✅ Note when this job started (for the 6-hour limit) (0s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/setup-node@v4 (3s)
- ✅ Cache the Camoufox browser download (18s)
- ✅ Install Flow dependencies and Camoufox (1m 33s)
- ✅ Get rclone for the Google Drive hand-off (1s)
- ✅ Restore saved Flow Cloud session (2s)
- ✅ Check that a saved Flow Cloud login session exists (0s)
- ✅ Make sure the working folders exist (0s)
- ✅ Get the prompts (3s)
- ✅ Drive folder name for this package (1s)
- ✅ Get the images of earlier runs of this package back from Google Drive (49s)
- ✅ Count the images this run starts with (0s)
- ✅ Route the browser through my phone (Tailscale exit node) (19s)
- ✅ Flow Cloud images, pass 1 (Camoufox, batches with pauses) (82m 23s)
- ⏭️ Time left for pass 2 (0s)
- ⏭️ Flow Cloud images, pass 2 (fresh browser, only what is still missing) (0s)
- ✅ Save refreshed Flow Cloud session (2s)
- ✅ Upload the images to Google Drive (and check the copy) (4s)
- ⏭️ Upload images (fallback, only when the Drive copy was not confirmed) (0s)
- ✅ Upload Flow debug files (5s)
- ✅ Check that every image exists (0s)
- ✅ Did the 6-hour limit cut this run short? (0s)
- ✅ Post Cache the Camoufox browser download (0s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-node@v4, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed
- warning: phone_link.js: anchor not found in camoufox_host.js - the phone stop is OFF there
- warning: phone_link.js: anchor not found in camoufox_host.js - the phone stop is OFF there

### flow: skipped (0s, runner: -)

### make: success (4m 46s, runner: GitHub Actions 1000002219)
- ✅ Set up job (2s)
- ✅ Free runner disk space (1m 11s)
- ✅ Run actions/checkout@v4 (7s)
- ✅ Run actions/setup-python@v5 (7s)
- ✅ Cache ffmpeg (2s)
- ✅ Install ffmpeg (0s)
- ✅ Install Python packages (1m 5s)
- ✅ Get voice, timing and prompts (2s)
- ✅ Get Flow images from Google Drive (made by Flow Laptop and/or Flow Cloud) (17s)
- ⏭️ Get Flow images (artifact, only when the Drive copy was not confirmed) (0s)
- ✅ Make the video (join only) (1m 12s)
- ✅ Upload the video (3s)
- ✅ Keep a copy as a release (8s)
- ✅ Get rclone (to keep a copy of the video on Google Drive) (1s)
- ✅ Keep a copy on Google Drive (26s)
- ✅ Post Cache ffmpeg (1s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

### continue: skipped (0s, runner: -)

### upload: skipped (0s, runner: -)

## Artifacts
- long-flow-debug (124485651 bytes)
- long-video (52774137 bytes)
- long-prep (24484005 bytes)

## Error lines (last 40)
~~~
01_prepare.log:132: 17:56:32 except Exception:
01_prepare.log:147: 17:56:32 except Exception:
~~~

Debug files: see files.md in this folder
