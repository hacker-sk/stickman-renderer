# Run #0087: Long Landscape Video: FAILURE

- Title: Rerun long landscape video (East India Company, 69 of 133 images on D…
- Trigger: push (event push, by hacker-sk)
- Started: 30 Dec 2026 09:24 IST, took 305m 45s
- Branch / commit: main / b67a462
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52674663387 (run number 68, attempt 1)
- Failed step: Check that every image exists
- Times inside the .log files are UTC

## Jobs and steps

### prepare: success (1m 34s, runner: GitHub Actions 1000001791)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (6s)
- ✅ Get the package (0s)
- ✅ Image mode (always Flow Cloud) (0s)
- ✅ Run actions/setup-python@v5 (6s)
- ✅ Cache ffmpeg (3s)
- ✅ Install ffmpeg (0s)
- ✅ Install Python packages (1m 0s)
- ✅ Cache Whisper and alignment models (9s)
- ✅ Restore voice chunks of this package (2s)
- ✅ Prepare voice, timing and Flow prompts (0s)
- ✅ Save voice chunks (1s)
- ✅ Keep the package with the prep files (a continuation run reads it from there) (0s)
- ✅ Upload voice, timing and prompts (3s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Cache ffmpeg (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

### flow_cloud: failure (303m 55s, runner: GitHub Actions 1000001792)
- ✅ Set up job (3s)
- ✅ Note when this job started (for the 6-hour limit) (1s)
- ✅ Run actions/checkout@v4 (8s)
- ✅ Run actions/setup-node@v4 (3s)
- ✅ Cache the Camoufox browser download (14s)
- ✅ Install Flow dependencies and Camoufox (1m 45s)
- ✅ Get rclone for the Google Drive hand-off (1s)
- ✅ Restore saved Flow Cloud session (0s)
- ✅ Check that a saved Flow Cloud login session exists (0s)
- ✅ Make sure the working folders exist (0s)
- ✅ Get the prompts (1s)
- ✅ Drive folder name for this package (0s)
- ✅ Get the images of earlier runs of this package back from Google Drive (25s)
- ✅ Count the images this run starts with (0s)
- ✅ Route the browser through my phone (Tailscale exit node) (18s)
- ✅ Flow Cloud images, pass 1 (Camoufox, batches with pauses) (195m 58s)
- ✅ Time left for pass 2 (0s)
- ✅ Flow Cloud images, pass 2 (fresh browser, only what is still missing) (104m 48s)
- ✅ Save refreshed Flow Cloud session (1s)
- ✅ Upload the images to Google Drive (and check the copy) (3s)
- ⏭️ Upload images (fallback, only when the Drive copy was not confirmed) (0s)
- ✅ Upload Flow debug files (4s)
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
- warning: ROTATION: no time left, other providers make the rest
- warning: Time budget used up - the remaining scenes are left for the next batch / round
- failure: LEDGER scene 101: Flow CREATED a picture for this prompt but NO file was saved for it - S101-A1-C1-ff9de775 [shape 1000x1000 is not 16:9] (files in downloads/rejected, see long_debug/image_ledger.md)
- warning: prompt=1 of 1 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=1000x1000 ratio_ok=false 57725B
- failure: LEDGER scene 100: Flow CREATED a picture for this prompt but NO file was saved for it - S100-A1-C1-ff9de775 [shape 1000x1000 is not 16:9] (files in downloads/rejected, see long_debug/image_ledger.md)
- warning: prompt=1 of 1 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=1000x1000 ratio_ok=false 57725B
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed
- warning: phone_link.js: anchor not found in camoufox_host.js - the phone stop is OFF there
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed
- warning: phone_link.js: anchor not found in camoufox_host.js - the phone stop is OFF there
- failure: Process completed with exit code 1.
- warning: prompt=4 of 6 | scene=- | last_result=timeout | attempts=1 | ui_status=timeout | candidates=none seen
- warning: prompt=3 of 6 | scene=- | last_result=timeout | attempts=2 | ui_status=timeout | candidates=none seen
- failure: LEDGER scene 084: Flow CREATED a picture for this prompt but NO file was saved for it - S084-A1-C1-ff9de775 [shape 1000x1000 is not 16:9] (files in downloads/rejected, see long_debug/image_ledger.md)
- warning: prompt=1 of 1 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=1000x1000 ratio_ok=false 57725B
- warning: prompt=2 of 3 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=none seen
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed
- warning: phone_link.js: anchor not found in camoufox_host.js - the phone stop is OFF there
- warning: prompt=2 of 7 | scene=- | last_result=failed | attempts=2 | ui_status=failed | candidates=none seen
- warning: Image ledger: the history could not be copied to Google Drive (timeout)
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed
- warning: phone_link.js: anchor not found in camoufox_host.js - the phone stop is OFF there

### flow: skipped (0s, runner: -)

### continue: success (4s, runner: GitHub Actions 1000001843)
- ✅ Set up job (0s)
- ✅ Start the continuation run (3s)
- ✅ Complete job (0s)

### make: skipped (0s, runner: -)

### upload: skipped (0s, runner: -)

## Artifacts
- long-flow-debug (145799457 bytes)
- long-prep (24484005 bytes)

## Error lines (last 40)
~~~
01_prepare.log:175: 03:54:30 except Exception:
01_prepare.log:190: 03:54:30 except Exception:
02_flow-cloud.part02.log:378: 05:36:03 ##[error]LEDGER scene 084: Flow CREATED a picture for this prompt but NO file was saved for it - S084-A1-C1-ff9de775 [shape 1000x1000 is not 16:9] (files in downloads/rejected, see long_debug/image_ledger.md)
02_flow-cloud.part03.log:290: 07:14:57 ##[error]Process completed with exit code 1.
02_flow-cloud.part03.log:753: 07:57:22 ##[error]LEDGER scene 100: Flow CREATED a picture for this prompt but NO file was saved for it - S100-A1-C1-ff9de775 [shape 1000x1000 is not 16:9] (files in downloads/rejected, see long_debug/image_ledger.md)
02_flow-cloud.part03.log:892: 08:13:01 ##[error]LEDGER scene 101: Flow CREATED a picture for this prompt but NO file was saved for it - S101-A1-C1-ff9de775 [shape 1000x1000 is not 16:9] (files in downloads/rejected, see long_debug/image_ledger.md)
02_flow-cloud.part04.log:349: 08:59:45 ##[error]Process completed with exit code 1.
02_flow-cloud.part04.log:564: 08:59:53 ##[error]Process completed with exit code 1.
~~~

## Around the failure in 02_flow-cloud

~~~
08:59:49   path: flow-batch/long_debug
flow-batch/debug

08:59:49   if-no-files-found: ignore
08:59:49   retention-days: 3
08:59:49   compression-level: 6
08:59:49   overwrite: false
08:59:49   include-hidden-files: false
08:59:49 env:
08:59:49   PLAYWRIGHT_BROWSERS_PATH: /home/runner/work/stickman-renderer/stickman-renderer/flow-batch/pw-browsers
08:59:49   JOB_START: 1798602964
08:59:49   IMAGES_BEFORE: 69
08:59:49   FLOW_PROXY: socks5://127.0.0.1:1055
08:59:49   CAMOUFOX_TZ: Asia/Kolkata
08:59:49 ##[endgroup]
08:59:49 (node:57942) [DEP0040] DeprecationWarning: The `punycode` module is deprecated. Please use a userland alternative instead.
08:59:49 (Use `node --trace-deprecation ...` to show where the warning was created)
08:59:49 Multiple search paths detected. Calculating the least common ancestor of all paths
08:59:49 The least common ancestor is /home/runner/work/stickman-renderer/stickman-renderer/flow-batch. This will be the root directory of the artifact
08:59:49 With the provided path, there will be 278 files uploaded
08:59:49 Artifact name is valid!
08:59:49 Root directory input is valid!
08:59:49 Beginning upload of artifact content to blob storage
08:59:49 (node:57942) [DEP0169] DeprecationWarning: `url.parse()` behavior is not standardized and prone to errors that have security implications. Use the WHATWG URL API instead. CVEs are not issued for `url.parse()` vulnerabilities.
08:59:49 Uploaded bytes 8388608
08:59:50 Uploaded bytes 16777216
08:59:50 Uploaded bytes 25165824
08:59:50 Uploaded bytes 33554432
08:59:50 Uploaded bytes 41943040
08:59:50 Uploaded bytes 50331648
08:59:51 Uploaded bytes 58720256
08:59:51 Uploaded bytes 67108864
08:59:51 Uploaded bytes 75497472
08:59:51 Uploaded bytes 83886080
08:59:51 Uploaded bytes 92274688
08:59:52 Uploaded bytes 100663296
08:59:52 Uploaded bytes 109051904
08:59:52 Uploaded bytes 117440512
08:59:52 Uploaded bytes 125829120
08:59:52 Uploaded bytes 134217728
08:59:53 Uploaded bytes 142606336
08:59:53 Uploaded bytes 145799457
08:59:53 Finished uploading artifact content to blob storage!
08:59:53 SHA256 digest of uploaded artifact zip is 0b3c95d9792b96b6551b4bdd2df52a50a744857848fcfcd5d62842b19d8ba7a7
08:59:53 Finalizing artifact upload
08:59:53 Artifact long-flow-debug.zip successfully finalized. Artifact ID 18226606132
08:59:53 Artifact long-flow-debug has been successfully uploaded! Final size is 145799457 bytes. Artifact ID is 18226606132
08:59:53 Artifact download URL: https://github.com/hacker-sk/stickman-renderer/actions/runs/52674663387/artifacts/18226606132
08:59:53 ##[group]Run node run_long.js --check
08:59:53 node run_long.js --check
08:59:53 shell: /usr/bin/bash -e {0}
08:59:53 env:
08:59:53   PLAYWRIGHT_BROWSERS_PATH: /home/runner/work/stickman-renderer/stickman-renderer/flow-batch/pw-browsers
08:59:53   JOB_START: 1798602964
08:59:53   IMAGES_BEFORE: 69
08:59:53   FLOW_PROXY: socks5://127.0.0.1:1055
08:59:53   CAMOUFOX_TZ: Asia/Kolkata
08:59:53 ##[endgroup]
08:59:53 LONG_IMAGES 105 of 133 | missing: 106,107,108,109,110,111,112,113,114,115,116,117,118,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133 | check only
08:59:53 ##[error]Process completed with exit code 1.
~~~

Debug files: see files.md in this folder
