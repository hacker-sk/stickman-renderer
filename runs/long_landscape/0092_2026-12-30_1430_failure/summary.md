# Run #0092: Long Landscape Video: FAILURE

- Title: Long Landscape Video
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 30 Dec 2026 14:30 IST, took 140m 3s
- Branch / commit: main / dec3966
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52716738177 (run number 69, attempt 1)
- Failed step: Check that every image exists
- Times inside the .log files are UTC

## Jobs and steps

### prepare: success (1m 47s, runner: GitHub Actions 1000001844)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (7s)
- ✅ Get the package (2s)
- ✅ Image mode (always Flow Cloud) (0s)
- ✅ Run actions/setup-python@v5 (7s)
- ✅ Cache ffmpeg (3s)
- ✅ Install ffmpeg (0s)
- ✅ Install Python packages (1m 7s)
- ✅ Cache Whisper and alignment models (11s)
- ✅ Restore voice chunks of this package (1s)
- ✅ Prepare voice, timing and Flow prompts (1s)
- ✅ Save voice chunks (1s)
- ✅ Keep the package with the prep files (a continuation run reads it from there) (0s)
- ✅ Upload voice, timing and prompts (2s)
- ✅ Post Cache Whisper and alignment models (1s)
- ✅ Post Cache ffmpeg (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

### flow_cloud: failure (138m 7s, runner: GitHub Actions 1000001848)
- ✅ Set up job (1s)
- ✅ Note when this job started (for the 6-hour limit) (0s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Cache the Camoufox browser download (16s)
- ✅ Install Flow dependencies and Camoufox (1m 14s)
- ✅ Get rclone for the Google Drive hand-off (0s)
- ✅ Restore saved Flow Cloud session (1s)
- ✅ Check that a saved Flow Cloud login session exists (0s)
- ✅ Make sure the working folders exist (0s)
- ✅ Get the prompts (1s)
- ✅ Drive folder name for this package (0s)
- ✅ Get the images of earlier runs of this package back from Google Drive (11s)
- ✅ Count the images this run starts with (0s)
- ✅ Route the browser through my phone (Tailscale exit node) (23s)
- ✅ Flow Cloud images, pass 1 (Camoufox, batches with pauses) (105m 34s)
- ✅ Time left for pass 2 (0s)
- ✅ Flow Cloud images, pass 2 (fresh browser, only what is still missing) (30m 11s)
- ✅ Save refreshed Flow Cloud session (1s)
- ✅ Upload the images to Google Drive (and check the copy) (2s)
- ⏭️ Upload images (fallback, only when the Drive copy was not confirmed) (0s)
- ✅ Upload Flow debug files (1s)
- ❌ Check that every image exists (0s)
- ✅ Did the 6-hour limit cut this run short? (0s)
- ⏭️ Post Cache the Camoufox browser download (0s)
- ⏭️ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/checkout@v4 (1s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-node@v4, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- failure: Process completed with exit code 1.
- failure: Process completed with exit code 1.
- failure: Phone offline: stopping the run. The images made so far are kept.
- warning: phone_link.js: anchor not found in camoufox_host.js - the phone stop is OFF there
- failure: Process completed with exit code 1.
- failure: Phone offline: stopping the run. The images made so far are kept.
- failure: LEDGER scene 106: Flow CREATED a picture for this prompt but NO file was saved for it - S106-A1-C1-ff9de775 [shape 1000x1000 is not 16:9] (files in downloads/rejected, see long_debug/image_ledger.md)
- failure: error=LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png. | where=at fail (/home/runner/work/stickman-renderer/stickman-renderer/flow-batch/slots/2/library_guard.js:99:15) <- at async Object.ensureRunLibrary (/home/runner/work/stickman-renderer/stickman-renderer/flow-batch/slots/2/library_guard.js:132:16
- failure: LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png.
- failure: error=LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png. | where=at fail (/home/runner/work/stickman-renderer/stickman-renderer/flow-batch/slots/1/library_guard.js:99:15) <- at async Object.ensureRunLibrary (/home/runner/work/stickman-renderer/stickman-renderer/flow-batch/slots/1/library_guard.js:132:16
- failure: LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png.
- failure: error=LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png. | where=at fail (/home/runner/work/stickman-renderer/stickman-renderer/flow-batch/slots/2/library_guard.js:99:15) <- at async Object.ensureRunLibrary (/home/runner/work/stickman-renderer/stickman-renderer/flow-batch/slots/2/library_guard.js:132:16
- failure: LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png.
- warning: Project rotation: the project of config.json did not open (deleted, or it belongs to another Google account)
- warning: Project rotation: new project not created (no 'New project' button found on https://flow.google.com/ and no other way opened a project) - using an existing project, a new one is tried again next run
- warning: Project rotation: no 'New project' button on the start page or the Projects tab (see debug/new-project-labels.txt) - trying the other ways
- warning: Project rotation: the saved project did not open (deleted, or it belongs to another Google account)
- warning: Project rotation: the project of config.json did not open (deleted, or it belongs to another Google account)
- warning: Project rotation: new project not created (no 'New project' button found on https://flow.google.com/ and no other way opened a project) - using an existing project, a new one is tried again next run
- warning: Project rotation: no 'New project' button on the start page or the Projects tab (see debug/new-project-labels.txt) - trying the other ways
- warning: Project rotation: the saved project did not open (deleted, or it belongs to another Google account)
- warning: Library guard: no Library for package key a770c5a6 on the page - creating it now, before any prompt is typed
- warning: phone_link.js: anchor not found in camoufox_host.js - the phone stop is OFF there

### flow: skipped (0s, runner: -)

### continue: skipped (0s, runner: -)

### make: skipped (0s, runner: -)

### upload: skipped (0s, runner: -)

## Artifacts
- long-flow-debug (7162762 bytes)
- long-prep (24484005 bytes)

## Error lines (last 40)
~~~
01_prepare.log:176: 09:00:14 except Exception:
01_prepare.log:191: 09:00:14 except Exception:
02_flow-cloud.part01.log:720: 09:12:51 ##[error]LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png.
02_flow-cloud.part01.log:723: 09:12:51 ##[error]error=LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png. | where=at fail (/home/runner
02_flow-cloud.part01.log:843: 09:23:54 ##[error]LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png.
02_flow-cloud.part01.log:846: 09:23:54 ##[error]error=LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png. | where=at fail (/home/runner
02_flow-cloud.part01.log:945: 09:32:36 ##[error]LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png.
02_flow-cloud.part01.log:948: 09:32:36 ##[error]error=LIBRARY PROBLEM: this package's new Library (package key a770c5a6) is not in Flow's sidebar. The batch was stopped before any prompt was typed, so nothing is made in the wrong place. See debug/library-guard-failed.png and debug/fresh-library.png. | where=at fail (/home/runner
02_flow-cloud.part02.log:138: 10:04:55 ##[error]LEDGER scene 106: Flow CREATED a picture for this prompt but NO file was saved for it - S106-A1-C1-ff9de775 [shape 1000x1000 is not 16:9] (files in downloads/rejected, see long_debug/image_ledger.md)
02_flow-cloud.part02.log:419: 10:49:43 ##[error]Phone offline: stopping the run. The images made so far are kept.
02_flow-cloud.part02.log:433: 10:49:45 ##[error]Process completed with exit code 1.
02_flow-cloud.part02.log:624: 11:19:55 ##[error]Phone offline: stopping the run. The images made so far are kept.
02_flow-cloud.part02.log:637: 11:19:56 ##[error]Process completed with exit code 1.
02_flow-cloud.part02.log:836: 11:20:00 ##[error]Process completed with exit code 1.
~~~

## Around the failure in 02_flow-cloud

~~~
11:19:59   1162402 scene_011.webp
11:19:59   1131834 scene_010.webp
11:19:59   1190522 scene_009.webp
11:19:59   1069086 scene_008.webp
11:19:59   1362026 scene_007.webp
11:19:59    924214 scene_006.webp
11:19:59    901856 scene_005.webp
11:19:59   1317492 scene_004.webp
11:19:59   1475634 scene_003.webp
11:19:59   1272792 scene_002.webp
11:19:59   1373154 scene_001.webp
11:19:59 
11:19:59 2026/12/30 11:19:59 NOTICE: gdrive: This remote uses rclone's shared Google Drive client_id, which will be heavily rate limited from 1st April 2027. Create your own client_id to avoid interruption: https://rclone.org/drive/#making-your-own-client-id
11:19:59 2026/12/30 11:19:59 NOTICE: Google drive root 'FlowBatch/long-a770c5a64d871bdb': 0 differences found
11:19:59 2026/12/30 11:19:59 NOTICE: Google drive root 'FlowBatch/long-a770c5a64d871bdb': 110 matching files
11:19:59 Drive copy verified: 110 file(s) in gdrive:FlowBatch/long-a770c5a64d871bdb
11:19:59 ##[group]Run actions/upload-artifact@v4
11:19:59 with:
11:19:59   name: long-flow-debug
11:19:59   path: flow-batch/long_debug
flow-batch/debug

11:19:59   if-no-files-found: ignore
11:19:59   retention-days: 3
11:19:59   compression-level: 6
11:19:59   overwrite: false
11:19:59   include-hidden-files: false
11:19:59 env:
11:19:59   PLAYWRIGHT_BROWSERS_PATH: /home/runner/work/stickman-renderer/stickman-renderer/flow-batch/pw-browsers
11:19:59   JOB_START: 1798621316
11:19:59   IMAGES_BEFORE: 105
11:19:59   FLOW_PROXY: socks5://127.0.0.1:1055
11:19:59 ##[endgroup]
11:19:59 (node:13022) [DEP0040] DeprecationWarning: The `punycode` module is deprecated. Please use a userland alternative instead.
11:19:59 (Use `node --trace-deprecation ...` to show where the warning was created)
11:19:59 Multiple search paths detected. Calculating the least common ancestor of all paths
11:19:59 The least common ancestor is /home/runner/work/stickman-renderer/stickman-renderer/flow-batch. This will be the root directory of the artifact
11:19:59 With the provided path, there will be 122 files uploaded
11:19:59 Artifact name is valid!
11:19:59 Root directory input is valid!
11:20:00 Beginning upload of artifact content to blob storage
11:20:00 (node:13022) [DEP0169] DeprecationWarning: `url.parse()` behavior is not standardized and prone to errors that have security implications. Use the WHATWG URL API instead. CVEs are not issued for `url.parse()` vulnerabilities.
11:20:00 Uploaded bytes 7162762
11:20:00 Finished uploading artifact content to blob storage!
11:20:00 SHA256 digest of uploaded artifact zip is 9d26dccc557652d2cf9aee0b251b448fc8542620dd647969329dea8961d68a20
11:20:00 Finalizing artifact upload
11:20:00 Artifact long-flow-debug.zip successfully finalized. Artifact ID 18235846323
11:20:00 Artifact long-flow-debug has been successfully uploaded! Final size is 7162762 bytes. Artifact ID is 18235846323
11:20:00 Artifact download URL: https://github.com/hacker-sk/stickman-renderer/actions/runs/52716738177/artifacts/18235846323
11:20:00 ##[group]Run node run_long.js --check
11:20:00 node run_long.js --check
11:20:00 shell: /usr/bin/bash -e {0}
11:20:00 env:
11:20:00   PLAYWRIGHT_BROWSERS_PATH: /home/runner/work/stickman-renderer/stickman-renderer/flow-batch/pw-browsers
11:20:00   JOB_START: 1798621316
11:20:00   IMAGES_BEFORE: 105
11:20:00   FLOW_PROXY: socks5://127.0.0.1:1055
11:20:00 ##[endgroup]
11:20:00 LONG_IMAGES 110 of 133 | missing: 106,112,113,114,115,116,117,118,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133 | check only
11:20:00 ##[error]Process completed with exit code 1.
~~~

Debug files: see files.md in this folder
