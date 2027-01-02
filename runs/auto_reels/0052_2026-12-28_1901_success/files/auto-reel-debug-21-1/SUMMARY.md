# Auto reel debug
53 requests, 14 with a problem

## By model
- api.cloudflare.com @cf/black-forest-labs/flux-2-klein-4b: 11 ok
- catbox.moe api.php: 1 HTTP 412
- generativelanguage.googleapis.com gemini-3.8-flash-tts: 1 ok
- integrate.api.nvidia.com minimaxai/minimax-m3.1-flash: 1 failed
- integrate.api.nvidia.com models: 2 ok
- integrate.api.nvidia.com moonshotai/kimi-k3.1-pro: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3-ultra-550b-a55b: 1 HTTP 404
- integrate.api.nvidia.com nvidia/nemotron-3.5-bolt-e4b: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3.5-lightning-30b-a3b: 1 failed, 1 ok, 1 rejected
- integrate.api.nvidia.com nvidia/nemotron-3.5-super-vl-120b-a12b: 11 accepted, 1 ok, 2 rejected
- integrate.api.nvidia.com poolside/laguna-xs-2.1: 1 ok
- integrate.api.nvidia.com qwen/qwen4-35b-a3b: 1 accepted, 2 ok
- integrate.api.nvidia.com stepfun-ai/step-5-preview: 1 failed
- integrate.api.nvidia.com thinkingmachines/inkling-2-mini: 6 accepted, 1 ok, 1 rejected
- integrate.api.nvidia.com thinkingmachines/inkling-2-small: 1 failed
- integrate.api.nvidia.com z-ai/glm-5.3-flash: 1 failed
- uguu.se upload: 1 failed

## Every problem
- #2 z-ai/glm-5.3-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0002-glm-5.3-flash.txt`
- #4 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0004-kimi-k3.1-pro.txt`
- #5 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0005-step-5-preview.txt`
- #9 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0009-minimax-m3.1-flash.txt`
- #10 thinkingmachines/inkling-2-small | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0010-inkling-2-small.txt`
- #11 nvidia/nemotron-3.5-bolt-e4b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0011-nemotron-3.5-bolt-e4b.txt`
- #13 nvidia/nemotron-3-ultra-550b-a55b | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0013-nemotron-3-ultra-550b-a55b.txt`
- #18 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0018-inkling-2-mini.txt`
- #26 nvidia/nemotron-3.5-lightning-30b-a3b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0026-nemotron-3.5-lightning-30b-a3b.txt`
- #32 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0032-nemotron-3.5-super-vl-120b-a12b.txt`
- #34 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the JSON is not complete: cut off, or a quote or brace is missing | `requests/0034-nemotron-3.5-super-vl-120b-a12b.txt`
- #36 nvidia/nemotron-3.5-lightning-30b-a3b | failed | the process ended before this reply was read | `requests/0036-nemotron-3.5-lightning-30b-a3b.txt`
- #52 upload | failed | ConnectionError: HTTPSConnectionPool(host='uguu.se', port=443): Max retries exceeded with url: /upload?output=text (Caused by NameResolutionError("HTTPSConnection(host='uguu.se', port=443): Failed to resolve 'uguu.se' ([Errno -3] Temporary failure in name resolution)")) | `requests/0052-upload.txt`
- #53 api.php | HTTP 412 | Invalid uploader | `requests/0053-api.php.txt`

## Warnings and errors in the log
```
none
```
