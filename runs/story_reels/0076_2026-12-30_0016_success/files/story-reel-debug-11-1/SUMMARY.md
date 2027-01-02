# Auto reel debug
65 requests, 22 with a problem

## By model
- api.cloudflare.com @cf/black-forest-labs/flux-2-klein-4b: 16 ok
- api.groq.com openai/gpt-oss-120b: 1 ok
- catbox.moe api.php: 1 HTTP 412
- generativelanguage.googleapis.com gemini-3.8-flash-tts: 1 ok
- integrate.api.nvidia.com minimaxai/minimax-m3.1-flash: 2 failed
- integrate.api.nvidia.com models: 3 ok
- integrate.api.nvidia.com moonshotai/kimi-k3.1-pro: 2 failed
- integrate.api.nvidia.com nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3-ultra-550b-a55b: 2 HTTP 404
- integrate.api.nvidia.com nvidia/nemotron-3.5-bolt-e4b: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3.5-lightning-30b-a3b: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3.5-super-vl-120b-a12b: 6 accepted, 3 failed, 1 ok
- integrate.api.nvidia.com poolside/laguna-xs-2.1: 1 ok
- integrate.api.nvidia.com qwen/qwen4-35b-a3b: 1 failed
- integrate.api.nvidia.com stepfun-ai/step-5-preview: 2 failed
- integrate.api.nvidia.com thinkingmachines/inkling-2-mini: 1 ok
- integrate.api.nvidia.com thinkingmachines/inkling-2-small: 2 failed
- integrate.api.nvidia.com z-ai/glm-5.3: 1 HTTP 410
- integrate.api.nvidia.com z-ai/glm-5.3-flash: 8 accepted, 2 failed, 1 ok
- openrouter.ai key: 1 ok
- openrouter.ai nvidia/nemotron-3.5-super-vl:free: 1 accepted
- openrouter.ai prime-intellect/intellect-4:free: 1 HTTP 429
- openrouter.ai z-ai/glm-5.3:free: 1 HTTP 429
- uguu.se upload: 1 failed

## Every problem
- #2 z-ai/glm-5.3-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0002-glm-5.3-flash.txt`
- #5 thinkingmachines/inkling-2-small | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0005-inkling-2-small.txt`
- #6 nvidia/nemotron-3-ultra-550b-a55b | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0006-nemotron-3-ultra-550b-a55b.txt`
- #7 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0007-step-5-preview.txt`
- #9 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0009-minimax-m3.1-flash.txt`
- #12 qwen/qwen4-35b-a3b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0012-qwen4-35b-a3b.txt`
- #13 nvidia/nemotron-3.5-bolt-e4b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0013-nemotron-3.5-bolt-e4b.txt`
- #14 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0014-kimi-k3.1-pro.txt`
- #16 z-ai/glm-5.3 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'z-ai/glm-5.3' has reached its end of life on 2026-10-28T08:00:00Z and is no longer available."} | `requests/0016-glm-5.3.txt`
- #18 thinkingmachines/inkling-2-small | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0018-inkling-2-small.txt`
- #19 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0019-step-5-preview.txt`
- #20 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0020-minimax-m3.1-flash.txt`
- #21 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0021-kimi-k3.1-pro.txt`
- #22 nvidia/nemotron-3-ultra-550b-a55b | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0022-nemotron-3-ultra-550b-a55b.txt`
- #32 nvidia/nemotron-3.5-super-vl-120b-a12b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=180) | `requests/0032-nemotron-3.5-super-vl-120b-a12b.txt`
- #33 nvidia/nemotron-3.5-super-vl-120b-a12b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=180) | `requests/0033-nemotron-3.5-super-vl-120b-a12b.txt`
- #34 nvidia/nemotron-3.5-super-vl-120b-a12b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=180) | `requests/0034-nemotron-3.5-super-vl-120b-a12b.txt`
- #40 z-ai/glm-5.3-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=180) | `requests/0040-glm-5.3-flash.txt`
- #42 z-ai/glm-5.3:free | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0042-glm-5.3-free.txt`
- #43 prime-intellect/intellect-4:free | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0043-intellect-4-free.txt`
- #64 upload | failed | ConnectionError: HTTPSConnectionPool(host='uguu.se', port=443): Max retries exceeded with url: /upload?output=text (Caused by NameResolutionError("HTTPSConnection(host='uguu.se', port=443): Failed to resolve 'uguu.se' ([Errno -3] Temporary failure in name resolution)")) | `requests/0064-upload.txt`
- #65 api.php | HTTP 412 | Invalid uploader | `requests/0065-api.php.txt`

## Warnings and errors in the log
```
none
```
