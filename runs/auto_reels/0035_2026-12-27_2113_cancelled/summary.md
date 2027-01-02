# Run #0035: Auto Reels (other accounts): CANCELLED

- Title: Auto reels: test run 10 (renders one reel, never posts)
- Trigger: push (event push, by hacker-sk)
- Started: 27 Dec 2026 21:13 IST, took 33m 16s
- Branch / commit: main / a07ff2d
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52132162722 (run number 16, attempt 1)
- Failed step: Write the package (free text models)
- Times inside the .log files are UTC

## Jobs and steps

### make: cancelled (33m 11s, runner: GitHub Actions 1000001292)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (9s)
- ⏭️ Check the Zernio key (0s)
- ⏭️ Get the Zernio poster (0s)
- ✅ Run actions/setup-python@v5 (12s)
- ✅ Cache Whisper and alignment models (16s)
- ✅ Install ffmpeg, fonts and Python packages (1m 10s)
- ✅ Get rclone (to put the finished video on Google Drive) (1s)
- ✅ Start the debug recorder (0s)
- 🚫 Write the package (free text models) (31m 15s)
- ⏭️ Voice and word timing (0s)
- ⏭️ Paid Gemini images (only when image_mode is gemini_paid) (0s)
- ⏭️ Make the video (0s)
- ✅ Keep the video (0s)
- ⏭️ Run actions/setup-node@v4 (0s)
- ⏭️ Post through Zernio to every connected account (0s)
- ⏭️ Remember the topic (0s)
- ✅ Build the debug summary (0s)
- ✅ Keep the debug files (2s)
- ⏭️ Post Cache Whisper and alignment models (0s)
- ⏭️ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- failure: The run was canceled by @hacker-sk.
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- failure: The operation was canceled.

## Artifacts
- auto-reel-debug-16-1 (337228 bytes)

## Error lines (last 40)
~~~
01_make.log:743: 16:16:56 ##[error]The operation was canceled.
~~~

## Around the failure in 01_make

~~~
15:45:41   OPENROUTER_API_KEY: ***
15:45:41   NVIDIA_API_KEY: ***
15:45:41   NVIDIA_API_KEY_2: ***
15:45:41   NVIDIA_API_KEY_3: ***
15:45:41   GROQ_MODEL: 
15:45:41   GROQ_MODEL_2: 
15:45:41   OPENROUTER_MODEL: 
15:45:41   OPENROUTER_MODELS: nvidia/nemotron-3-ultra-550b-a55b:free,z-ai/glm-5.3:free,prime-intellect/intellect-4:free,particle-ai/particle-1:free,nvidia/nemotron-3.5-super-vl:free,google/gemma-4-31b-it:free
15:45:41 ##[endgroup]
15:45:41 [nvidia] not in the model list: deepseek v41flash
15:45:41 [auto] model check: nvidia/nemotron-3-ultra-550b-a55b | SKIP | HTTP 404
15:45:41 [auto] model check: nvidia/nemotron-3.5-lightning-30b-a3b | OK | answered in 0 s
15:45:41 [auto] model check: nvidia/nemotron-3-nano-omni-30b-a3b-reasoning | OK | answered in 0 s
15:45:41 [auto] model check: thinkingmachines/inkling-2-mini | OK | answered in 0 s
15:45:41 [auto] model check: nvidia/nemotron-3.5-super-vl-120b-a12b | OK | answered in 0 s
15:45:41 [auto] model check: qwen/qwen4-35b-a3b | OK | answered in 0 s
15:45:46 [auto] model check: poolside/laguna-xs-2.1 | OK | answered in 6 s
15:46:04 [auto] model check: z-ai/glm-5.3-flash | OK | answered in 23 s
15:46:11 [auto] model check: minimaxai/minimax-m3.1-flash | SKIP | HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30)[auto] model check: thinkingmachines/inkling-2-small | SKIP | HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed
15:46:11 
15:46:11 [auto] model check: stepfun-ai/step-5-preview | SKIP | HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30)
15:46:11 [auto] model check: moonshotai/kimi-k3.1-pro | SKIP | HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30)
15:46:11 [auto] model check: nvidia/nemotron-3.5-bolt-e4b | SKIP | HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30)
15:46:11 [auto] order: NVIDIA z-ai/glm-5.3-flash, nvidia/nemotron-3.5-super-vl-120b-a12b, thinkingmachines/inkling-2-mini, qwen/qwen4-35b-a3b, nvidia/nemotron-3.5-lightning-30b-a3b, poolside/laguna-xs-2.1, nvidia/nemotron-3-nano-omni-30b-a3b-reasoning (3 key(s)), then Groq, then OpenRouter
15:46:11 [auto] NVIDIA lists: bigcode/starcoder2-15b, fastino/gliner2-pii, google/gemma-3-12b-it, google/gemma-3-4b-it, minimaxai/minimax-m3.1-flash, moonshotai/kimi-k3.1-pro, nvidia/ai-synthetic-video-detector, nvidia/cosmos-reason2-8b, nvidia/embed-qa-4, nvidia/ising-calibration-1.5-31b, nvidia/ll
15:46:11 [auto] step: topic brief
15:47:59 [auto] nvidia-key1 z-ai/glm-5.3-flash: substring not found
15:49:33 [auto] answer from nvidia-key1 z-ai/glm-5.3-flash
15:49:33 [auto] step: fact check
15:49:33 [auto] step: script
15:50:14 [auto] answer from nvidia-key2 nvidia/nemotron-3.5-super-vl-120b-a12b
15:53:03 [auto] nvidia-key1 z-ai/glm-5.3-flash: substring not found
15:57:09 [auto] nvidia-key1 z-ai/glm-5.3-flash: substring not found
15:59:58 [auto] answer from nvidia-key1 nvidia/nemotron-3.5-super-vl-120b-a12b
15:59:58 [auto] step: script review
16:01:13 [auto] nvidia-key1 z-ai/glm-5.3-flash: no reply: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=75)
16:03:13 [auto] answer from nvidia-key1 thinkingmachines/inkling-2-mini
16:03:13 [auto] step: visual plan
16:06:49 [auto] nvidia-key1 nvidia/nemotron-3.5-super-vl-120b-a12b: Expecting ',' delimiter: line 59 column 6 (char 3132)
16:09:36 [auto] answer from nvidia-key1 nvidia/nemotron-3.5-super-vl-120b-a12b
16:09:36 [auto] step: picture plan
16:09:36 [auto] step:[auto] step: picture plan
16:09:36  picture plan
16:10:19 [auto] answer from nvidia-key2 nvidia/nemotron-3.5-super-vl-120b-a12b
16:10:19 [auto] step: picture check
16:10:54 [auto] answer from nvidia-key3 nvidia/nemotron-3.5-super-vl-120b-a12b
16:10:54 [auto] step: picture check
16:11:22 [auto] answer from nvidia-key2 nvidia/nemotron-3.5-super-vl-120b-a12b
16:11:22 [auto] step: picture plan
16:11:40 [auto] nvidia-key1 nvidia/nemotron-3.5-super-vl-120b-a12b: substring not found
16:11:53 [auto] answer from nvidia-key2 nvidia/nemotron-3.5-super-vl-120b-a12b
16:11:53 [auto] step: picture check
16:12:43 [auto] answer from nvidia-key3 nvidia/nemotron-3.5-super-vl-120b-a12b
16:13:21 [auto] nvidia-key1 nvidia/nemotron-3.5-super-vl-120b-a12b: substring not found
16:13:27 [auto] answer from nvidia-key2 nvidia/nemotron-3.5-super-vl-120b-a12b
16:13:42 [auto] answer from nvidia-key1 thinkingmachines/inkling-2-mini
16:13:42 [auto] step: picture check
16:15:10 [auto] nvidia-key1 nvidia/nemotron-3.5-super-vl-120b-a12b: substring not found
16:16:50 [auto] nvidia-key1 nvidia/nemotron-3.5-super-vl-120b-a12b: substring not found
16:16:56 ##[error]The operation was canceled.
~~~

Debug files: see files.md in this folder
