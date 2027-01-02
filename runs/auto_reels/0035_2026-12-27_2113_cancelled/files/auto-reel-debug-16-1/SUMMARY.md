# Auto reel debug
37 requests, 16 with a problem

## By model
- integrate.api.nvidia.com minimaxai/minimax-m3.1-flash: 1 failed
- integrate.api.nvidia.com models: 2 ok
- integrate.api.nvidia.com moonshotai/kimi-k3.1-pro: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3-ultra-550b-a55b: 1 HTTP 404
- integrate.api.nvidia.com nvidia/nemotron-3.5-bolt-e4b: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3.5-lightning-30b-a3b: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3.5-super-vl-120b-a12b: 9 accepted, 1 ok, 5 rejected
- integrate.api.nvidia.com poolside/laguna-xs-2.1: 1 ok
- integrate.api.nvidia.com qwen/qwen4-35b-a3b: 1 ok
- integrate.api.nvidia.com stepfun-ai/step-5-preview: 1 failed
- integrate.api.nvidia.com thinkingmachines/inkling-2-mini: 2 accepted, 1 no reply, 1 ok
- integrate.api.nvidia.com thinkingmachines/inkling-2-small: 1 failed
- integrate.api.nvidia.com z-ai/glm-5.3-flash: 1 accepted, 1 failed, 1 ok, 3 rejected

## Every problem
- #5 thinkingmachines/inkling-2-small | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0005-inkling-2-small.txt`
- #6 nvidia/nemotron-3-ultra-550b-a55b | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0006-nemotron-3-ultra-550b-a55b.txt`
- #7 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0007-kimi-k3.1-pro.txt`
- #8 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0008-step-5-preview.txt`
- #11 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0011-minimax-m3.1-flash.txt`
- #12 nvidia/nemotron-3.5-bolt-e4b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0012-nemotron-3.5-bolt-e4b.txt`
- #16 z-ai/glm-5.3-flash | rejected | not readable JSON: substring not found | `requests/0016-glm-5.3-flash.txt`
- #19 z-ai/glm-5.3-flash | rejected | not readable JSON: substring not found | `requests/0019-glm-5.3-flash.txt`
- #20 z-ai/glm-5.3-flash | rejected | not readable JSON: substring not found | `requests/0020-glm-5.3-flash.txt`
- #22 z-ai/glm-5.3-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=75) | `requests/0022-glm-5.3-flash.txt`
- #24 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: Expecting ',' delimiter: line 59 column 6 (char 3132) | `requests/0024-nemotron-3.5-super-vl-120b-a12b.txt`
- #27 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: substring not found | `requests/0027-nemotron-3.5-super-vl-120b-a12b.txt`
- #32 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: substring not found | `requests/0032-nemotron-3.5-super-vl-120b-a12b.txt`
- #35 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: substring not found | `requests/0035-nemotron-3.5-super-vl-120b-a12b.txt`
- #36 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | not readable JSON: substring not found | `requests/0036-nemotron-3.5-super-vl-120b-a12b.txt`
- #37 thinkingmachines/inkling-2-mini | no reply |  | `requests/0037-inkling-2-mini.txt`

## Warnings and errors in the log
```
none
```
