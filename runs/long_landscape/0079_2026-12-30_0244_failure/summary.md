# Run #0079: Long Landscape Video: FAILURE

- Title: Long Landscape Video
- Trigger: started by a workflow (event workflow_dispatch, by github-actions[bot])
- Started: 30 Dec 2026 02:44 IST, took 7m 43s
- Branch / commit: main / 6d68041
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52615168775 (run number 67, attempt 1)
- Failed step: Route the browser through my phone (Tailscale exit node), Check that every image exists
- Times inside the .log files are UTC

## Jobs and steps

### prepare: success (1m 56s, runner: GitHub Actions 1000001715)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Get the package (4s)
- ✅ Image mode (always Flow Cloud) (0s)
- ✅ Run actions/setup-python@v5 (8s)
- ✅ Cache ffmpeg (3s)
- ✅ Install ffmpeg (0s)
- ✅ Install Python packages (1m 9s)
- ✅ Cache Whisper and alignment models (14s)
- ✅ Restore voice chunks of this package (3s)
- ✅ Prepare voice, timing and Flow prompts (1s)
- ✅ Save voice chunks (1s)
- ✅ Keep the package with the prep files (a continuation run reads it from there) (0s)
- ✅ Upload voice, timing and prompts (3s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Cache ffmpeg (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (1s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

### flow_cloud: failure (5m 36s, runner: GitHub Actions 1000001721)
- ✅ Set up job (4s)
- ✅ Note when this job started (for the 6-hour limit) (1s)
- ✅ Run actions/checkout@v4 (7s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Cache the Camoufox browser download (20s)
- ✅ Install Flow dependencies and Camoufox (1m 51s)
- ✅ Get rclone for the Google Drive hand-off (1s)
- ✅ Restore saved Flow Cloud session (3s)
- ✅ Check that a saved Flow Cloud login session exists (0s)
- ✅ Make sure the working folders exist (0s)
- ✅ Get the prompts (3s)
- ✅ Drive folder name for this package (0s)
- ✅ Get the images of earlier runs of this package back from Google Drive (10s)
- ✅ Count the images this run starts with (0s)
- ❌ Route the browser through my phone (Tailscale exit node) (2m 15s)
- ⏭️ Flow Cloud images, pass 1 (Camoufox, batches with pauses) (0s)
- ⏭️ Time left for pass 2 (0s)
- ⏭️ Flow Cloud images, pass 2 (fresh browser, only what is still missing) (0s)
- ✅ Save refreshed Flow Cloud session (2s)
- ✅ Upload the images to Google Drive (and check the copy) (29s)
- ⏭️ Upload images (fallback, only when the Drive copy was not confirmed) (0s)
- ✅ Upload Flow debug files (2s)
- ❌ Check that every image exists (0s)
- ✅ Did the 6-hour limit cut this run short? (0s)
- ⏭️ Post Cache the Camoufox browser download (0s)
- ⏭️ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-node@v4, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- failure: Process completed with exit code 1.
- failure: Process completed with exit code 1.
- failure: Cannot reach the internet through the phone. Check: Tailscale is on, 'Run as exit node' is on and approved, mobile data works.

### flow: skipped (0s, runner: -)

### make: skipped (0s, runner: -)

### continue: skipped (0s, runner: -)

### upload: skipped (0s, runner: -)

## Artifacts
- long-prep (24484005 bytes)
- long-flow-debug (5784 bytes)

## Error lines (last 40)
~~~
01_prepare.log:132: 21:14:20 except Exception:
01_prepare.log:147: 21:14:20 except Exception:
02_flow-cloud.log:626: 21:21:12 ##[error]Cannot reach the internet through the phone. Check: Tailscale is on, 'Run as exit node' is on and approved, mobile data works.
02_flow-cloud.log:697: 21:21:12 ##[error]Process completed with exit code 1.
02_flow-cloud.log:852: 21:21:45 ##[error]Process completed with exit code 1.
~~~

## Around the failure in 02_flow-cloud

~~~
21:21:42   1385220 scene_013.webp
21:21:42   1213192 scene_012.webp
21:21:42   1162402 scene_011.webp
21:21:42   1131834 scene_010.webp
21:21:42   1190522 scene_009.webp
21:21:42   1069086 scene_008.webp
21:21:42   1362026 scene_007.webp
21:21:42    924214 scene_006.webp
21:21:42    901856 scene_005.webp
21:21:42   1317492 scene_004.webp
21:21:42   1475634 scene_003.webp
21:21:42   1272792 scene_002.webp
21:21:42   1373154 scene_001.webp
21:21:42 
21:21:42 2026/12/29 21:21:42 NOTICE: gdrive: This remote uses rclone's shared Google Drive client_id, which will be heavily rate limited from 1st April 2027. Create your own client_id to avoid interruption: https://rclone.org/drive/#making-your-own-client-id
21:21:43 2026/12/29 21:21:43 NOTICE: Google drive root 'FlowBatch/long-a770c5a64d871bdb': 0 differences found
21:21:43 2026/12/29 21:21:43 NOTICE: Google drive root 'FlowBatch/long-a770c5a64d871bdb': 69 matching files
21:21:43 Drive copy verified: 69 file(s) in gdrive:FlowBatch/long-a770c5a64d871bdb
21:21:43 ##[group]Run actions/upload-artifact@v4
21:21:43 with:
21:21:43   name: long-flow-debug
21:21:43   path: flow-batch/long_debug
flow-batch/debug

21:21:43   if-no-files-found: ignore
21:21:43   retention-days: 3
21:21:43   compression-level: 6
21:21:43   overwrite: false
21:21:43   include-hidden-files: false
21:21:43 env:
21:21:43   PLAYWRIGHT_BROWSERS_PATH: /home/runner/work/stickman-renderer/stickman-renderer/flow-batch/pw-browsers
21:21:43   JOB_START: 1798578978
21:21:43   IMAGES_BEFORE: 69
21:21:43 ##[endgroup]
21:21:43 (node:4082) [DEP0040] DeprecationWarning: The `punycode` module is deprecated. Please use a userland alternative instead.
21:21:43 (Use `node --trace-deprecation ...` to show where the warning was created)
21:21:43 Multiple search paths detected. Calculating the least common ancestor of all paths
21:21:43 The least common ancestor is /home/runner/work/stickman-renderer/stickman-renderer/flow-batch. This will be the root directory of the artifact
21:21:43 With the provided path, there will be 3 files uploaded
21:21:43 Artifact name is valid!
21:21:43 Root directory input is valid!
21:21:44 Beginning upload of artifact content to blob storage
21:21:44 (node:4082) [DEP0169] DeprecationWarning: `url.parse()` behavior is not standardized and prone to errors that have security implications. Use the WHATWG URL API instead. CVEs are not issued for `url.parse()` vulnerabilities.
21:21:44 Uploaded bytes 5784
21:21:44 Finished uploading artifact content to blob storage!
21:21:44 SHA256 digest of uploaded artifact zip is 0c439dec071d165e77c10c45be05c76985d58409d2027d2152a0b22cbf525fc4
21:21:44 Finalizing artifact upload
21:21:45 Artifact long-flow-debug.zip successfully finalized. Artifact ID 18184796791
21:21:45 Artifact long-flow-debug has been successfully uploaded! Final size is 5784 bytes. Artifact ID is 18184796791
21:21:45 Artifact download URL: https://github.com/hacker-sk/stickman-renderer/actions/runs/52615168775/artifacts/18184796791
21:21:45 ##[group]Run node run_long.js --check
21:21:45 node run_long.js --check
21:21:45 shell: /usr/bin/bash -e {0}
21:21:45 env:
21:21:45   PLAYWRIGHT_BROWSERS_PATH: /home/runner/work/stickman-renderer/stickman-renderer/flow-batch/pw-browsers
21:21:45   JOB_START: 1798578978
21:21:45   IMAGES_BEFORE: 69
21:21:45 ##[endgroup]
21:21:45 LONG_IMAGES 69 of 133 | missing: 70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133 | check only
21:21:45 ##[error]Process completed with exit code 1.
~~~

Debug files: see files.md in this folder
