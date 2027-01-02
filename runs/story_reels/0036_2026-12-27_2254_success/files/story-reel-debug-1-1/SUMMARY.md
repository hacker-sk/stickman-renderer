# Auto reel debug
68 requests, 22 with a problem

## By model
- api.cloudflare.com @cf/black-forest-labs/flux-2-klein-4b: 16 ok
- catbox.moe api.php: 1 HTTP 412
- generativelanguage.googleapis.com gemini-3.8-flash-tts: 1 ok
- integrate.api.nvidia.com minimaxai/minimax-m3.1-flash: 1 failed
- integrate.api.nvidia.com models: 2 ok
- integrate.api.nvidia.com moonshotai/kimi-k3.1-pro: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3-ultra-550b-a55b: 1 HTTP 404
- integrate.api.nvidia.com nvidia/nemotron-3.5-bolt-e4b: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3.5-lightning-30b-a3b: 1 accepted, 1 ok, 1 rejected
- integrate.api.nvidia.com nvidia/nemotron-3.5-super-vl-120b-a12b: 13 accepted, 1 ok, 5 rejected
- integrate.api.nvidia.com poolside/laguna-xs-2.1: 1 ok
- integrate.api.nvidia.com qwen/qwen4-35b-a3b: 1 accepted, 1 ok, 2 rejected
- integrate.api.nvidia.com stepfun-ai/step-5-preview: 1 failed
- integrate.api.nvidia.com thinkingmachines/inkling-2-mini: 2 HTTP 503, 6 accepted, 1 ok, 3 rejected
- integrate.api.nvidia.com thinkingmachines/inkling-2-small: 1 failed
- integrate.api.nvidia.com z-ai/glm-5.3-flash: 1 failed
- uguu.se upload: 1 failed

## Every problem
- #2 z-ai/glm-5.3-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0002-glm-5.3-flash.txt`
- #5 thinkingmachines/inkling-2-small | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0005-inkling-2-small.txt`
- #6 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0006-kimi-k3.1-pro.txt`
- #7 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0007-step-5-preview.txt`
- #9 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0009-minimax-m3.1-flash.txt`
- #10 nvidia/nemotron-3.5-bolt-e4b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0010-nemotron-3.5-bolt-e4b.txt`
- #14 nvidia/nemotron-3-ultra-550b-a55b | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0014-nemotron-3-ultra-550b-a55b.txt`
- #17 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0017-inkling-2-mini.txt`
- #18 thinkingmachines/inkling-2-mini | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0018-inkling-2-mini.txt`
- #19 thinkingmachines/inkling-2-mini | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0019-inkling-2-mini.txt`
- #20 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0020-nemotron-3.5-super-vl-120b-a12b.txt`
- #21 qwen/qwen4-35b-a3b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0021-qwen4-35b-a3b.txt`
- #22 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0022-inkling-2-mini.txt`
- #27 qwen/qwen4-35b-a3b | rejected | script: missing hook | `requests/0027-qwen4-35b-a3b.txt`
- #28 nvidia/nemotron-3.5-lightning-30b-a3b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0028-nemotron-3.5-lightning-30b-a3b.txt`
- #34 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0034-nemotron-3.5-super-vl-120b-a12b.txt`
- #35 thinkingmachines/inkling-2-mini | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0035-inkling-2-mini.txt`
- #40 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the JSON is not complete: cut off, or a quote or brace is missing | `requests/0040-nemotron-3.5-super-vl-120b-a12b.txt`
- #46 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0046-nemotron-3.5-super-vl-120b-a12b.txt`
- #48 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: the reply was empty: all the answer room went on thinking | `requests/0048-nemotron-3.5-super-vl-120b-a12b.txt`
- #67 upload | failed | ConnectionError: HTTPSConnectionPool(host='uguu.se', port=443): Max retries exceeded with url: /upload?output=text (Caused by NameResolutionError("HTTPSConnection(host='uguu.se', port=443): Failed to resolve 'uguu.se' ([Errno -3] Temporary failure in name resolution)")) | `requests/0067-upload.txt`
- #68 api.php | HTTP 412 | Invalid uploader | `requests/0068-api.php.txt`

## Warnings and errors in the log
```
none
```
