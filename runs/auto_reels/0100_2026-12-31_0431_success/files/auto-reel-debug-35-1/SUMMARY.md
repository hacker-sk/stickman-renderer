# Auto reel debug
62 requests, 23 with a problem

## By model
- api.cloudflare.com @cf/black-forest-labs/flux-2-klein-4b: 13 ok
- api.groq.com openai/gpt-oss-120b: 1 ok
- catbox.moe api.php: 1 HTTP 412
- generativelanguage.googleapis.com gemini-3.8-flash-tts: 1 ok
- integrate.api.nvidia.com minimaxai/minimax-m3.1-flash: 2 failed
- integrate.api.nvidia.com models: 3 ok
- integrate.api.nvidia.com moonshotai/kimi-k3.1-pro: 2 failed
- integrate.api.nvidia.com nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3-ultra-550b-a55b: 1 HTTP 502, 12 accepted, 1 ok, 2 rejected
- integrate.api.nvidia.com nvidia/nemotron-3.5-bolt-e4b: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3.5-lightning-30b-a3b: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3.5-super-vl-120b-a12b: 1 HTTP 404, 1 HTTP 502
- integrate.api.nvidia.com poolside/laguna-xs-2.1: 1 HTTP 502
- integrate.api.nvidia.com qwen/qwen4-35b-a3b: 1 failed
- integrate.api.nvidia.com stepfun-ai/step-5-preview: 2 failed
- integrate.api.nvidia.com thinkingmachines/inkling-2-mini: 1 ok
- integrate.api.nvidia.com thinkingmachines/inkling-2-small: 4 HTTP 529, 3 accepted, 1 ok
- integrate.api.nvidia.com z-ai/glm-5.3: 1 HTTP 410
- integrate.api.nvidia.com z-ai/glm-5.3-flash: 2 failed
- openrouter.ai key: 1 ok
- uguu.se upload: 1 failed

## Every problem
- #2 z-ai/glm-5.3-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0002-glm-5.3-flash.txt`
- #3 nvidia/nemotron-3.5-super-vl-120b-a12b | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function id 'b300b2c8-f52e-40c2-aa0c-6a55fd5e50e1' version 'null': Specified function in account '[LONG_TOKEN]' is not found"} | `requests/0003-nemotron-3.5-super-vl-120b-a12b.txt`
- #6 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0006-kimi-k3.1-pro.txt`
- #7 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0007-step-5-preview.txt`
- #8 qwen/qwen4-35b-a3b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0008-qwen4-35b-a3b.txt`
- #10 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0010-minimax-m3.1-flash.txt`
- #11 thinkingmachines/inkling-2-small | HTTP 529 | {"message":"Service temporarily overloaded","type":"Overloaded","code":529} | `requests/0011-inkling-2-small.txt`
- #12 nvidia/nemotron-3.5-bolt-e4b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0012-nemotron-3.5-bolt-e4b.txt`
- #13 poolside/laguna-xs-2.1 | HTTP 502 | {"type":"about:blank","title":"Bad Gateway","status":502,"detail":"Upstream request failed."} | `requests/0013-laguna-xs-2.1.txt`
- #16 z-ai/glm-5.3 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'z-ai/glm-5.3' has reached its end of life on 2026-10-28T08:00:00Z and is no longer available."} | `requests/0016-glm-5.3.txt`
- #17 z-ai/glm-5.3-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0017-glm-5.3-flash.txt`
- #18 nvidia/nemotron-3.5-super-vl-120b-a12b | HTTP 502 | {"type":"about:blank","title":"Bad Gateway","status":502,"detail":"Upstream request failed."} | `requests/0018-nemotron-3.5-super-vl-120b-a12b.txt`
- #20 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0020-kimi-k3.1-pro.txt`
- #21 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0021-step-5-preview.txt`
- #22 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0022-minimax-m3.1-flash.txt`
- #29 thinkingmachines/inkling-2-small | HTTP 529 | {"message":"Service temporarily overloaded","type":"Overloaded","code":529} | `requests/0029-inkling-2-small.txt`
- #30 thinkingmachines/inkling-2-small | HTTP 529 | {"message":"Service temporarily overloaded","type":"Overloaded","code":529} | `requests/0030-inkling-2-small.txt`
- #31 thinkingmachines/inkling-2-small | HTTP 529 | {"message":"Service temporarily overloaded","type":"Overloaded","code":529} | `requests/0031-inkling-2-small.txt`
- #32 nvidia/nemotron-3-ultra-550b-a55b | rejected | script: every line must be 5 to 12 words: line 1 has 13 words | `requests/0032-nemotron-3-ultra-550b-a55b.txt`
- #34 nvidia/nemotron-3-ultra-550b-a55b | HTTP 502 | {"type":"about:blank","title":"Bad Gateway","status":502,"detail":"Upstream request failed."} | `requests/0034-nemotron-3-ultra-550b-a55b.txt`
- #44 nvidia/nemotron-3-ultra-550b-a55b | rejected | picture check: shots must have exactly 1 items | `requests/0044-nemotron-3-ultra-550b-a55b.txt`
- #61 upload | failed | ConnectionError: HTTPSConnectionPool(host='uguu.se', port=443): Max retries exceeded with url: /upload?output=text (Caused by NameResolutionError("HTTPSConnection(host='uguu.se', port=443): Failed to resolve 'uguu.se' ([Errno -3] Temporary failure in name resolution)")) | `requests/0061-upload.txt`
- #62 api.php | HTTP 412 | Invalid uploader | `requests/0062-api.php.txt`

## Warnings and errors in the log
```
none
```
