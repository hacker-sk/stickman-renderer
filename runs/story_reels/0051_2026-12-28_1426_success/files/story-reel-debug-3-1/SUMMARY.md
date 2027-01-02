# Auto reel debug
81 requests, 30 with a problem

## By model
- api.cloudflare.com @cf/black-forest-labs/flux-2-klein-4b: 20 ok
- catbox.moe api.php: 1 HTTP 412
- generativelanguage.googleapis.com gemini-3.8-flash-tts: 1 ok
- integrate.api.nvidia.com minimaxai/minimax-m3.1-flash: 1 failed
- integrate.api.nvidia.com models: 2 ok
- integrate.api.nvidia.com moonshotai/kimi-k3.1-pro: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3-ultra-550b-a55b: 1 HTTP 404
- integrate.api.nvidia.com nvidia/nemotron-3.5-bolt-e4b: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3.5-lightning-30b-a3b: 1 accepted, 1 ok, 3 rejected
- integrate.api.nvidia.com nvidia/nemotron-3.5-super-vl-120b-a12b: 15 accepted, 1 ok, 5 rejected
- integrate.api.nvidia.com poolside/laguna-xs-2.1: 1 accepted, 1 ok, 1 rejected
- integrate.api.nvidia.com qwen/qwen4-35b-a3b: 1 failed
- integrate.api.nvidia.com stepfun-ai/step-5-preview: 1 failed
- integrate.api.nvidia.com thinkingmachines/inkling-2-mini: 5 HTTP 503, 6 accepted, 1 ok, 6 rejected
- integrate.api.nvidia.com thinkingmachines/inkling-2-small: 1 failed
- integrate.api.nvidia.com z-ai/glm-5.3-flash: 1 failed
- uguu.se upload: 1 failed

## Every problem
- #2 z-ai/glm-5.3-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0002-glm-5.3-flash.txt`
- #5 thinkingmachines/inkling-2-small | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0005-inkling-2-small.txt`
- #6 nvidia/nemotron-3-ultra-550b-a55b | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0006-nemotron-3-ultra-550b-a55b.txt`
- #7 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0007-kimi-k3.1-pro.txt`
- #8 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0008-step-5-preview.txt`
- #10 nvidia/nemotron-3.5-bolt-e4b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0010-nemotron-3.5-bolt-e4b.txt`
- #12 qwen/qwen4-35b-a3b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0012-qwen4-35b-a3b.txt`
- #13 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0013-minimax-m3.1-flash.txt`
- #16 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the JSON is not complete: cut off, or a quote or brace is missing | `requests/0016-nemotron-3.5-super-vl-120b-a12b.txt`
- #17 thinkingmachines/inkling-2-mini | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0017-inkling-2-mini.txt`
- #18 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0018-inkling-2-mini.txt`
- #21 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0021-inkling-2-mini.txt`
- #22 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0022-nemotron-3.5-super-vl-120b-a12b.txt`
- #23 nvidia/nemotron-3.5-lightning-30b-a3b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0023-nemotron-3.5-lightning-30b-a3b.txt`
- #24 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0024-inkling-2-mini.txt`
- #27 nvidia/nemotron-3.5-lightning-30b-a3b | rejected | not readable JSON: the JSON is not complete: cut off, or a quote or brace is missing | `requests/0027-nemotron-3.5-lightning-30b-a3b.txt`
- #29 poolside/laguna-xs-2.1 | rejected | script: voice_style is too short, describe the delivery in detail | `requests/0029-laguna-xs-2.1.txt`
- #31 thinkingmachines/inkling-2-mini | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0031-inkling-2-mini.txt`
- #33 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0033-inkling-2-mini.txt`
- #35 thinkingmachines/inkling-2-mini | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0035-inkling-2-mini.txt`
- #37 thinkingmachines/inkling-2-mini | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0037-inkling-2-mini.txt`
- #38 thinkingmachines/inkling-2-mini | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0038-inkling-2-mini.txt`
- #39 nvidia/nemotron-3.5-lightning-30b-a3b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0039-nemotron-3.5-lightning-30b-a3b.txt`
- #40 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0040-inkling-2-mini.txt`
- #42 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0042-nemotron-3.5-super-vl-120b-a12b.txt`
- #43 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the JSON is not complete: cut off, or a quote or brace is missing | `requests/0043-inkling-2-mini.txt`
- #54 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the JSON is not complete: cut off, or a quote or brace is missing | `requests/0054-nemotron-3.5-super-vl-120b-a12b.txt`
- #55 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0055-nemotron-3.5-super-vl-120b-a12b.txt`
- #80 upload | failed | ConnectionError: HTTPSConnectionPool(host='uguu.se', port=443): Max retries exceeded with url: /upload?output=text (Caused by NameResolutionError("HTTPSConnection(host='uguu.se', port=443): Failed to resolve 'uguu.se' ([Errno -3] Temporary failure in name resolution)")) | `requests/0080-upload.txt`
- #81 api.php | HTTP 412 | Invalid uploader | `requests/0081-api.php.txt`

## Warnings and errors in the log
```
none
```
