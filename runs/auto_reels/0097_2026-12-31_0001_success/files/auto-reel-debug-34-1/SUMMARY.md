# Auto reel debug
49 requests, 12 with a problem

## By model
- api.cloudflare.com @cf/black-forest-labs/flux-2-klein-4b: 9 ok
- api.groq.com openai/gpt-oss-120b: 1 ok
- catbox.moe api.php: 1 HTTP 412
- generativelanguage.googleapis.com gemini-3.8-flash-tts: 1 ok
- integrate.api.nvidia.com minimaxai/minimax-m3.1-flash: 2 failed
- integrate.api.nvidia.com models: 3 ok
- integrate.api.nvidia.com moonshotai/kimi-k3.1-pro: 1 HTTP 502, 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3-ultra-550b-a55b: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3.5-bolt-e4b: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3.5-lightning-30b-a3b: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3.5-super-vl-120b-a12b: 2 HTTP 502, 13 accepted, 1 ok
- integrate.api.nvidia.com poolside/laguna-xs-2.1: 1 ok
- integrate.api.nvidia.com qwen/qwen4-35b-a3b: 1 ok
- integrate.api.nvidia.com stepfun-ai/step-5-preview: 2 failed
- integrate.api.nvidia.com thinkingmachines/inkling-2-mini: 1 ok
- integrate.api.nvidia.com thinkingmachines/inkling-2-small: 1 ok
- integrate.api.nvidia.com z-ai/glm-5.3: 1 HTTP 410
- integrate.api.nvidia.com z-ai/glm-5.3-flash: 1 ok
- openrouter.ai key: 1 ok
- uguu.se upload: 1 failed

## Every problem
- #4 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0004-step-5-preview.txt`
- #5 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0005-minimax-m3.1-flash.txt`
- #12 nvidia/nemotron-3.5-bolt-e4b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0012-nemotron-3.5-bolt-e4b.txt`
- #14 moonshotai/kimi-k3.1-pro | HTTP 502 | {"type":"about:blank","title":"Bad Gateway","status":502,"detail":"Upstream request failed."} | `requests/0014-kimi-k3.1-pro.txt`
- #16 z-ai/glm-5.3 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'z-ai/glm-5.3' has reached its end of life on 2026-10-28T08:00:00Z and is no longer available."} | `requests/0016-glm-5.3.txt`
- #17 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0017-kimi-k3.1-pro.txt`
- #18 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0018-step-5-preview.txt`
- #19 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0019-minimax-m3.1-flash.txt`
- #28 nvidia/nemotron-3.5-super-vl-120b-a12b | HTTP 502 | {"type":"about:blank","title":"Bad Gateway","status":502,"detail":"Upstream request failed."} | `requests/0028-nemotron-3.5-super-vl-120b-a12b.txt`
- #33 nvidia/nemotron-3.5-super-vl-120b-a12b | HTTP 502 | {"type":"about:blank","title":"Bad Gateway","status":502,"detail":"Upstream request failed."} | `requests/0033-nemotron-3.5-super-vl-120b-a12b.txt`
- #48 upload | failed | ConnectionError: HTTPSConnectionPool(host='uguu.se', port=443): Max retries exceeded with url: /upload?output=text (Caused by NameResolutionError("HTTPSConnection(host='uguu.se', port=443): Failed to resolve 'uguu.se' ([Errno -3] Temporary failure in name resolution)")) | `requests/0048-upload.txt`
- #49 api.php | HTTP 412 | Invalid uploader | `requests/0049-api.php.txt`

## Warnings and errors in the log
```
none
```
