# Auto reel debug
57 requests, 18 with a problem

## By model
- api.cloudflare.com @cf/black-forest-labs/flux-2-klein-4b: 12 ok
- catbox.moe api.php: 1 HTTP 412
- generativelanguage.googleapis.com gemini-3.8-flash-tts: 1 ok
- integrate.api.nvidia.com minimaxai/minimax-m3.1-flash: 1 failed
- integrate.api.nvidia.com models: 2 ok
- integrate.api.nvidia.com moonshotai/kimi-k3.1-pro: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3-ultra-550b-a55b: 1 HTTP 404
- integrate.api.nvidia.com nvidia/nemotron-3.5-bolt-e4b: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3.5-lightning-30b-a3b: 1 accepted, 1 ok, 3 rejected
- integrate.api.nvidia.com nvidia/nemotron-3.5-super-vl-120b-a12b: 12 accepted, 1 ok, 3 rejected
- integrate.api.nvidia.com poolside/laguna-xs-2.1: 1 accepted, 1 ok
- integrate.api.nvidia.com qwen/qwen4-35b-a3b: 1 failed
- integrate.api.nvidia.com stepfun-ai/step-5-preview: 1 failed
- integrate.api.nvidia.com thinkingmachines/inkling-2-mini: 1 HTTP 503, 5 accepted, 1 ok, 1 rejected
- integrate.api.nvidia.com thinkingmachines/inkling-2-small: 1 failed
- integrate.api.nvidia.com z-ai/glm-5.3-flash: 1 failed
- uguu.se upload: 1 failed

## Every problem
- #2 z-ai/glm-5.3-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0002-glm-5.3-flash.txt`
- #5 thinkingmachines/inkling-2-small | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0005-inkling-2-small.txt`
- #6 nvidia/nemotron-3-ultra-550b-a55b | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0006-nemotron-3-ultra-550b-a55b.txt`
- #7 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0007-kimi-k3.1-pro.txt`
- #8 qwen/qwen4-35b-a3b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0008-qwen4-35b-a3b.txt`
- #10 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0010-minimax-m3.1-flash.txt`
- #11 nvidia/nemotron-3.5-bolt-e4b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0011-nemotron-3.5-bolt-e4b.txt`
- #14 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0014-step-5-preview.txt`
- #18 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0018-inkling-2-mini.txt`
- #20 nvidia/nemotron-3.5-lightning-30b-a3b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0020-nemotron-3.5-lightning-30b-a3b.txt`
- #23 nvidia/nemotron-3.5-lightning-30b-a3b | rejected | script: characters must be an object | `requests/0023-nemotron-3.5-lightning-30b-a3b.txt`
- #26 nvidia/nemotron-3.5-lightning-30b-a3b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0026-nemotron-3.5-lightning-30b-a3b.txt`
- #30 thinkingmachines/inkling-2-mini | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0030-inkling-2-mini.txt`
- #31 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the JSON is not complete: cut off, or a quote or brace is missing | `requests/0031-nemotron-3.5-super-vl-120b-a12b.txt`
- #36 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0036-nemotron-3.5-super-vl-120b-a12b.txt`
- #39 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the JSON is not complete: cut off, or a quote or brace is missing | `requests/0039-nemotron-3.5-super-vl-120b-a12b.txt`
- #56 upload | failed | ConnectionError: HTTPSConnectionPool(host='uguu.se', port=443): Max retries exceeded with url: /upload?output=text (Caused by NameResolutionError("HTTPSConnection(host='uguu.se', port=443): Failed to resolve 'uguu.se' ([Errno -3] Temporary failure in name resolution)")) | `requests/0056-upload.txt`
- #57 api.php | HTTP 412 | Invalid uploader | `requests/0057-api.php.txt`

## Warnings and errors in the log
```
none
```
