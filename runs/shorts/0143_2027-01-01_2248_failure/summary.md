# Run #0143: Hindi Shorts: FAILURE

- Title: New reel: wolf and lamb, who is guilty (flow_cloud)
- Trigger: push (event push, by hacker-sk)
- Started: 01 Jan 2027 22:48 IST, took 202m 55s
- Branch / commit: main / 4c3d996
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/53172095068 (run number 148, attempt 1)
- Failed step: Make the video and publish it
- Times inside the .log files are UTC

## Jobs and steps

### prepare: success (2m 13s, runner: GitHub Actions 1000002459)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (4s)
- ✅ Check the package (0s)
- ✅ Check the package (narration must be Devanagari) (1s)
- ✅ Run actions/setup-python@v5 (4s)
- ✅ Gemini paid images (package key image_mode gemini_paid) (0s)
- ✅ Image mode (package key image_mode, qwen by default) (0s)
- ✅ Cache ffmpeg (2s)
- ✅ Install ffmpeg (0s)
- ✅ Install Python packages (59s)
- ✅ Cache Whisper and alignment models (8s)
- ✅ Prepare voice and forced-alignment word timing (50s)
- ⏭️ Get rclone (Gemini queue on Drive) (0s)
- ⏭️ Restore the saved voice and word timing (Gemini ready run) (0s)
- ✅ Upload prepared voice, word timing and tagged prompts (1s)
- ⏭️ Gemini paid images (make now / submit the batch) (0s)
- ⏭️ Upload the Gemini pictures (now mode) (0s)
- ⏭️ Upload the Gemini paid API debug files (0s)
- ✅ Post Cache Whisper and alignment models (0s)
- ✅ Post Cache ffmpeg (0s)
- ✅ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (1s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

### Flow Cloud (GitHub VM): success (196m 19s, runner: GitHub Actions 1000002461)
- ✅ Set up job (4s)
- ✅ Run actions/checkout@v4 (6s)
- ✅ Get the tagged prompts (2s)
- ✅ Flow settings from the package (key flow_cloud) (0s)
- ✅ Run actions/setup-node@v4 (4s)
- ✅ Cache the Camoufox browser download (19s)
- ⏭️ Download ZAPI Flow extension (0s)
- ✅ Install Flow dependencies (1m 34s)
- ✅ Restore saved Flow Cloud session (2s)
- ✅ Check that a saved Flow Cloud login session exists (0s)
- ✅ Restore saved Flow Cloud browser history (1s)
- ✅ Make sure the browser profile folders exist (0s)
- ✅ Route the browser through my phone (Tailscale exit node) (21s)
- ✅ Get rclone (for the Google Drive upload) (1s)
- ✅ Drive folder name for this run (0s)
- ✅ Run Flow Cloud, direct engine, pass 1 (typed prompts, batches, pauses, one Flow tab) (193m 24s)
- ✅ Put the batch images together (0s)
- ✅ Check which scenes are still missing (1s)
- ⏭️ Set the pass 1 pictures aside for pass 2 (0s)
- ⏭️ Run Flow Cloud, direct engine, pass 2 (fresh browser, only the missing scenes) (0s)
- ⏭️ Put the pass 2 batch images together (0s)
- ⏭️ Put the pass 2 images together with the pass 1 images (0s)
- ⏭️ Run Flow Cloud batch (extension engine, fresh session after every block) (0s)
- ✅ Upload the images to Google Drive (and check the copy) (6s)
- ✅ Save refreshed Flow Cloud session (2s)
- ✅ Save Flow Cloud browser history (1s)
- ✅ Upload Flow images (3s)
- ✅ Upload Flow debug files (3s)
- ✅ Post Cache the Camoufox browser download (0s)
- ✅ Post Run actions/setup-node@v4 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (1s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache/restore@v4, actions/cache/save@v4, actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-node@v4, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- warning: Library guard: no Library for package key e7699a61 on the page - creating it now, before any prompt is typed

### Flow Laptop (home laptop): skipped (0s, runner: -)

### make: failure (4m 14s, runner: GitHub Actions 1000002505)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (7s)
- ✅ Run actions/setup-python@v5 (8s)
- ✅ Cache ffmpeg (2s)
- ✅ Cache font packages (1s)
- ✅ Install ffmpeg and fonts (5s)
- ✅ Install Python packages (1m 10s)
- ✅ Cache Whisper and alignment models (10s)
- ✅ Get the prepared voice, word timing and tags (1s)
- ✅ Get Flow images from Google Drive (6s)
- ✅ Get Flow images (artifact) (2s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Check the image keys (names only, never the values) (0s)
- ✅ Image mode and Flow status (0s)
- ❌ Make the video and publish it (2m 0s)
- ✅ Collect the debug files (JPEG, each picture once) (0s)
- ✅ Upload the debug sheets (reference sheets and the package) (1s)
- ✅ Upload the debug scenes (scene pictures and sent texts) (0s)
- ✅ Keep a copy as a release (16s)
- ⏭️ Save topic history (0s)
- ⏭️ Post Cache Whisper and alignment models (0s)
- ⏭️ Post Cache font packages (0s)
- ⏭️ Post Cache ffmpeg (0s)
- ⏭️ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/download-artifact@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- failure: Process completed with exit code 1.

## Artifacts
- run-debug-sheets (25615 bytes)
- flow-images (43049787 bytes)
- flow-debug (77054584 bytes)
- flow-prep (2714135 bytes)

## Error lines (last 40)
~~~
02_flow-cloud-github-vm.part01.log:148: 17:21:03 except Exception:
02_flow-cloud-github-vm.part01.log:156: 17:21:03     except Exception:
04_make.log:1071: 20:41:07 Traceback (most recent call last):
04_make.log:1074: 20:41:07 RuntimeError: Buffer publishing problem: YouTube: Automatic publishing to YouTube is not available on the Free plan right now. Use notification scheduling (Notify Me) instead, or upgrade your plan.
04_make.log:1075: 20:41:07 ##[error]Process completed with exit code 1.
~~~

## Around the failure in 04_make

~~~
20:39:09 [render] voice 77.5s
20:39:09 [render] word timing: reused the timing saved before Flow (223 words), alignment not run again
20:39:09 [render] image fields: 32 of 32 scenes carry fields, the others use their single prompt text
20:39:09 [render] image 5: ok via flow (scene_05.png)
20:39:09 [render] image 6: ok via flow (scene_06.png)
20:39:09 [render] image 2: ok via flow (scene_02.png)
20:39:09 [render] image 3: ok via flow (scene_03.png)
20:39:09 [render] image 1: ok via flow (scene_01.png)
20:39:09 [render] image 4: ok via flow (scene_04.png)
20:39:09 [render] image 8: ok via flow (scene_08.png)
20:39:09 [render] image 7: ok via flow (scene_07.png)
20:39:09 [render] image 9: ok via flow (scene_09.png)
20:39:09 [render] image 12: ok via flow (scene_12.png)
20:39:09 [render] image 10: ok via flow (scene_10.png)
20:39:09 [render] image 11: ok via flow (scene_11.png)
20:39:09 [render] image 13: ok via flow (scene_13.png)
20:39:09 [render] image 15: ok via flow (scene_15.png)
20:39:09 [render] image 14: ok via flow (scene_14.png)
20:39:09 [render] image 18: ok via flow (scene_18.png)
20:39:09 [render] image 16: ok via flow (scene_16.png)
20:39:10 [render] image 17: ok via flow (scene_17.png)
20:39:10 [render] image 19: ok via flow (scene_19.png)
20:39:10 [render] image 22: ok via flow (scene_22.png)
20:39:10 [render] image 20: ok via flow (scene_20.png)
20:39:10 [render] image 21: ok via flow (scene_21.png)
20:39:10 [render] image 23: ok via flow (scene_23.png)
20:39:10 [render] image 24: ok via flow (scene_24.png)
20:39:10 [render] image 25: ok via flow (scene_25.png)
20:39:10 [render] image 26: ok via flow (scene_26.png)
20:39:10 [render] image 27: ok via flow (scene_27.png)
20:39:10 [render] image 28: ok via flow (scene_28.png)
20:39:10 [render] image 29: ok via flow (scene_29.png)
20:39:10 [render] image 31: ok via flow (scene_31.png)
20:39:10 [render] image 30: ok via flow (scene_30.png)
20:39:10 [render] image 32: ok via flow (scene_32.png)
20:39:11 [render] music: story tags [thought_provoking 1.00, society_truth 0.85, reflective 0.70, wisdom 0.60, sad 0.20, emotional_story 0.20], energy 2.0 , tempo any , about 88 s, ranking 42 songs
20:39:11 [render]   #1 6.39 kabira.mp3 {"fit": 6.75, "energy": 7.5, "voice": 6.0, "viral": 9.0, "motif": 0.0, "tempo": 6.0, "bpm": null, "short_by": 0, "penalty": 0.0}
20:39:11 [render]   #2 6.39 kun-faya-kun.mp3 {"fit": 6.97, "energy": 7.5, "voice": 5.0, "viral": 9.0, "motif": 0.0, "tempo": 6.0, "bpm": null, "short_by": 0, "penalty": 0.0}
20:39:11 [render]   #3 6.27 emotional_08.mp3 {"fit": 6.43, "energy": 10.0, "voice": 10.0, "viral": 3.0, "motif": 0.0, "tempo": 6.0, "bpm": null, "short_by": 0, "penalty": 0.0}
20:39:11 [render]   #4 5.89 channa-mereya.mp3 {"fit": 4.48, "energy": 10.0, "voice": 6.0, "viral": 10.0, "motif": 3.5, "tempo": 6.0, "bpm": null, "short_by": 0, "penalty": 0.0}
20:39:11 [render]   #5 5.75 kho-gaye-hum-kahan.mp3 {"fit": 4.89, "energy": 10.0, "voice": 8.0, "viral": 8.0, "motif": 0.0, "tempo": 6.0, "bpm": null, "short_by": 0, "penalty": 0.0}
20:39:11 [render] music: picked kabira.mp3 - starts at 15.0 s
20:39:11 [render] mix: voice levelled to -15 LUFS, song levelled to -27 LUFS, ducked further under the voice, song starts at 15.0 s
20:39:18 [render] caption highlight colour for this video: (30, 144, 255)
20:39:18 [render] motions: ['slide_down', 'focus', 'pan_right', 'slide_up', 'focus', 'zoom_in', 'slide_down', 'slide_up', 'focus', 'slide_up', 'focus', 'pan_left', 'focus', 'slide_down', 'slide_up', 'pan_left', 'slide_up', 'zoom_out', 'zoom_in', 'pan_right', 'zoom_out', 'focus', 'pan_right', 'focus'
20:39:18 [render] banner: promo_banner_4.mp4 (gap 110 px under the picture, slides in after 8.0 s)
20:39:20 [render] banner strip: 960x288 at x 60, y 1530-1818, 531 frames looping (captions end near y 1420)
20:40:52 [render] video done 78.5s 23.3MB
20:40:52 [render] thumbnail end frame: no thumbnail image, the video stays as it is
20:40:53 [render] uguu upload failed: HTTPSConnectionPool(host='uguu.se', port=443): Max retries exceeded with url: /upload?output=text (Caused by NameResolutionError("HTTPSConnection(host
20:40:55 [render] No callback URL; result: {"status": "error", "video_urls": [], "duration": 78.45, "music": "kabira.mp3", "images_used": ["flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "flow", "
20:40:55 [drive_host] uploading output/video.mp4 (23264166 bytes) to gdrive:FlowBatch/videos/hindi-video-148.mp4
20:41:02 [drive_host] video on Google Drive: gdrive:FlowBatch/videos/hindi-video-148.mp4 -> https://drive.google.com/uc?export=download&id=1nFv8G7gWzmOGO9gGDY5TfuXtxREyz_-X
20:41:03 [buffer] YouTube failed: Automatic publishing to YouTube is not available on the Free plan right now. Use notification scheduling (Notify Me) instead, or upgrade your plan.
20:41:05 [buffer] Instagram scheduled
20:41:07 Traceback (most recent call last):
20:41:07   File "/home/runner/work/stickman-renderer/stickman-renderer/pipeline/run_shorts.py", line 256, in main
20:41:07     raise RuntimeError('Buffer publishing problem: ' + ('; '.join(errors) or 'no channel accepted the video'))
20:41:07 RuntimeError: Buffer publishing problem: YouTube: Automatic publishing to YouTube is not available on the Free plan right now. Use notification scheduling (Notify Me) instead, or upgrade your plan.
20:41:07 ##[error]Process completed with exit code 1.
~~~

Debug files: see files.md in this folder
