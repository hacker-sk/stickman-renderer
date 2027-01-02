# Run #0077: Long Landscape Video: FAILURE

- Title: Revise rerun information in jobs/rerun.txt
- Trigger: push (event push, by hacker-sk)
- Started: 29 Dec 2026 21:37 IST, took 306m 12s
- Branch / commit: main / 90ada0d
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52560043420 (run number 66, attempt 1)
- Failed step: Check that every image exists
- Times inside the .log files are UTC

## Jobs and steps

### prepare: success (1m 32s, runner: GitHub Actions 1000001659)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Get the package (0s)
- ✅ Image mode (always Flow Cloud) (0s)
- ✅ Run actions/setup-python@v5 (8s)
- ✅ Cache ffmpeg (3s)
- ✅ Install ffmpeg (0s)
- ✅ Install Python packages (51s)
- ✅ Cache Whisper and alignment models (13s)
- ✅ Restore voice chunks of this package (1s)
- ✅ Prepare voice, timing and Flow prompts (1s)
- ✅ Save voice chunks (1s)
- ✅ Keep the package with the prep files (a continuation run reads it from there) (0s)
- ✅ Upload voice, timing and prompts (3s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Cache ffmpeg (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

### flow_cloud: failure (304m 25s, runner: GitHub Actions 1000001660)
- ✅ Set up job (1s)
- ✅ Note when this job started (for the 6-hour limit) (1s)
- ✅ Run actions/checkout@v4 (6s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Cache the Camoufox browser download (21s)
- ✅ Install Flow dependencies and Camoufox (1m 44s)
- ✅ Get rclone for the Google Drive hand-off (1s)
- ✅ Restore saved Flow Cloud session (2s)
- ✅ Check that a saved Flow Cloud login session exists (0s)
- ✅ Make sure the working folders exist (0s)
- ✅ Get the prompts (3s)
- ✅ Drive folder name for this package (0s)
- ✅ Get the images of earlier runs of this package back from Google Drive (5s)
- ✅ Count the images this run starts with (0s)
- ✅ Route the browser through my phone (Tailscale exit node) (21s)
- ✅ Flow Cloud images, pass 1 (Camoufox, batches with pauses) (195m 28s)
- ✅ Time left for pass 2 (0s)
- ✅ Flow Cloud images, pass 2 (fresh browser, only what is still missing) (105m 51s)
- ✅ Save refreshed Flow Cloud session (2s)
- ✅ Upload the images to Google Drive (and check the copy) (3s)
- ⏭️ Upload images (fallback, only when the Drive copy was not confirmed) (0s)
- ✅ Upload Flow debug files (7s)
- ❌ Check that every image exists (0s)
- ✅ Did the 6-hour limit cut this run short? (0s)
- ⏭️ Post Cache the Camoufox browser download (0s)
- ⏭️ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-node@v4, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- notice: 6-hour limit reached with images missing: a continuation run will be started.
- failure: Process completed with exit code 1.
- failure: Process completed with exit code 1.
- failure: LEDGER scene 070: Flow CREATED a picture for this prompt but NO file was saved for it - S070-A1-C1-ff9de775 [shape 1000x1000 is not 16:9] (files in downloads/rejected, see long_debug/image_ledger.md)
- warning: prompt=7 of 7 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=none seen
- warning: prompt=6 of 7 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=none seen
- warning: prompt=5 of 7 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=none seen
- warning: prompt=4 of 7 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=none seen
- warning: prompt=3 of 7 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=none seen
- warning: prompt=2 of 7 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=none seen
- warning: prompt=1 of 7 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=1000x1000 ratio_ok=false 57725B
- warning: prompt=6 of 6 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=none seen
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed
- failure: Process completed with exit code 1.
- failure: missing_prompts=none | saved_in_this_batch=1 | block_retries_used=2 of 5
- warning: Flow shows 'We noticed some unusual activity' at prompt 1
- warning: Flow block retry 1 of 5: waiting 180 s on the same Flow page, then trying again (no reload)
- warning: prompt=1 of 1 | scene=- | attempt_of_this_prompt=2 | seconds_since_typing_started=82 | block_retries_used=0 of 5 | seconds_left_in_batch=555
- warning: Flow shows 'We noticed some unusual activity' at prompt 1
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed
- warning: Image ledger: the history could not be copied to Google Drive (timeout)
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed
- warning: Project rotation: no 'New project' button and no existing project - opening a new project by sending one short prompt from the start page (FLOW_PROJECT_VIA_PROMPT=off to switch off)
- warning: Project rotation: load try 1 of 3 failed for https://labs.google/fx/tools/flow (frame.goto: Timeout 90000ms exceeded.)
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed

### flow: skipped (0s, runner: -)

### continue: success (4s, runner: GitHub Actions 1000001714)
- ✅ Set up job (0s)
- ✅ Start the continuation run (3s)
- ✅ Complete job (0s)

### make: skipped (0s, runner: -)

### upload: skipped (0s, runner: -)

## Artifacts
- long-flow-debug (156376646 bytes)
- long-prep (24484005 bytes)

## Error lines (last 40)
~~~
01_prepare.log:132: 16:08:09 except Exception:
01_prepare.log:147: 16:08:09 except Exception:
02_flow-cloud.part03.log:212: 19:27:50 ##[error]missing_prompts=none | saved_in_this_batch=1 | block_retries_used=2 of 5
02_flow-cloud.part03.log:238: 19:27:55 ##[error]Process completed with exit code 1.
02_flow-cloud.part04.log:378: 21:13:30 ##[error]LEDGER scene 070: Flow CREATED a picture for this prompt but NO file was saved for it - S070-A1-C1-ff9de775 [shape 1000x1000 is not 16:9] (files in downloads/rejected, see long_debug/image_ledger.md)
02_flow-cloud.part04.log:405: 21:13:46 ##[error]Process completed with exit code 1.
02_flow-cloud.part04.log:585: 21:13:58 ##[error]Process completed with exit code 1.
~~~

## Around the failure in 02_flow-cloud

~~~
flow-batch/debug

21:13:51   if-no-files-found: ignore
21:13:51   retention-days: 3
21:13:51   compression-level: 6
21:13:51   overwrite: false
21:13:51   include-hidden-files: false
21:13:51 env:
21:13:51   PLAYWRIGHT_BROWSERS_PATH: /home/runner/work/stickman-renderer/stickman-renderer/flow-batch/pw-browsers
21:13:51   JOB_START: 1798560580
21:13:51   IMAGES_BEFORE: 25
21:13:51   FLOW_PROXY: socks5://127.0.0.1:1055
21:13:51   CAMOUFOX_TZ: Asia/Kolkata
21:13:51 ##[endgroup]
21:13:52 (node:23011) [DEP0040] DeprecationWarning: The `punycode` module is deprecated. Please use a userland alternative instead.
21:13:52 (Use `node --trace-deprecation ...` to show where the warning was created)
21:13:52 Multiple search paths detected. Calculating the least common ancestor of all paths
21:13:52 The least common ancestor is /home/runner/work/stickman-renderer/stickman-renderer/flow-batch. This will be the root directory of the artifact
21:13:52 With the provided path, there will be 290 files uploaded
21:13:52 Artifact name is valid!
21:13:52 Root directory input is valid!
21:13:52 Beginning upload of artifact content to blob storage
21:13:52 (node:23011) [DEP0169] DeprecationWarning: `url.parse()` behavior is not standardized and prone to errors that have security implications. Use the WHATWG URL API instead. CVEs are not issued for `url.parse()` vulnerabilities.
21:13:53 Uploaded bytes 8388608
21:13:53 Uploaded bytes 16777216
21:13:54 Uploaded bytes 25165824
21:13:54 Uploaded bytes 33554432
21:13:54 Uploaded bytes 41943040
21:13:54 Uploaded bytes 50331648
21:13:54 Uploaded bytes 58720256
21:13:54 Uploaded bytes 67108864
21:13:55 Uploaded bytes 75497472
21:13:55 Uploaded bytes 83886080
21:13:55 Uploaded bytes 92274688
21:13:55 Uploaded bytes 100663296
21:13:56 Uploaded bytes 109051904
21:13:56 Uploaded bytes 117440512
21:13:56 Uploaded bytes 125829120
21:13:56 Uploaded bytes 134217728
21:13:57 Uploaded bytes 142606336
21:13:57 Uploaded bytes 150994944
21:13:57 Uploaded bytes 156376646
21:13:57 Finished uploading artifact content to blob storage!
21:13:57 SHA256 digest of uploaded artifact zip is 3a206df4b763f52f12042928328bf0832a90e1e4fb7611ab1dc1602ef3d84dcd
21:13:57 Finalizing artifact upload
21:13:58 Artifact long-flow-debug.zip successfully finalized. Artifact ID 18185216071
21:13:58 Artifact long-flow-debug has been successfully uploaded! Final size is 156376646 bytes. Artifact ID is 18185216071
21:13:58 Artifact download URL: https://github.com/hacker-sk/stickman-renderer/actions/runs/52560043420/artifacts/18185216071
21:13:58 ##[group]Run node run_long.js --check
21:13:58 node run_long.js --check
21:13:58 shell: /usr/bin/bash -e {0}
21:13:58 env:
21:13:58   PLAYWRIGHT_BROWSERS_PATH: /home/runner/work/stickman-renderer/stickman-renderer/flow-batch/pw-browsers
21:13:58   JOB_START: 1798560580
21:13:58   IMAGES_BEFORE: 25
21:13:58   FLOW_PROXY: socks5://127.0.0.1:1055
21:13:58   CAMOUFOX_TZ: Asia/Kolkata
21:13:58 ##[endgroup]
21:13:58 LONG_IMAGES 69 of 133 | missing: 70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133 | check only
21:13:58 ##[error]Process completed with exit code 1.
~~~

Debug files: see files.md in this folder
