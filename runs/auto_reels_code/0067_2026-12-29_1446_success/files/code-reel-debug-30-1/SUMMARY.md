# Code reel debug
Run 30, attempt 1, commit 6b308ad1
70 requests, 28 with a problem

## By model
- groq qwen/qwen3.8-27b: 16 requests (16 accepted), 0 empty or cut off, average 1 s
- nvidia GET models: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia deepseek-ai/deepseek-v4.1-flash: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia minimaxai/minimax-m3.1-flash: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia moonshotai/kimi-k3.1-pro: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3-ultra-550b-a55b: 1 requests (1 HTTP 404), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-bolt-e4b: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3.5-lightning-30b-a3b: 1 requests (1 replied), 0 empty or cut off, average 1 s
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b: 27 requests (1 HTTP 503, 18 accepted, 7 rejected, 1 replied), 0 empty or cut off, average 172 s
- nvidia poolside/laguna-xs-2.1: 1 requests (1 replied), 0 empty or cut off, average 6 s
- nvidia qwen/qwen3.5-397b-a17b: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia qwen/qwen4-35b-a3b: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia stepfun-ai/step-5-preview: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia thinkingmachines/inkling-2-mini: 3 requests (1 HTTP 503, 1 accepted, 1 replied), 0 empty or cut off, average 41 s
- nvidia thinkingmachines/inkling-2-small: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia z-ai/glm-5.3-flash: 2 requests (2 failed), 0 empty or cut off, average 90 s
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free: 1 requests (1 HTTP 404), 0 empty or cut off, average 0 s
- openrouter particle-ai/particle-1:free: 1 requests (1 HTTP 429), 0 empty or cut off, average 0 s
- openrouter prime-intellect/intellect-4:free: 3 requests (3 HTTP 429), 0 empty or cut off, average 0 s
- openrouter z-ai/glm-5.3:free: 3 requests (3 HTTP 429), 0 empty or cut off, average 1 s

## Top failure reasons by model
- nvidia deepseek-ai/deepseek-v4.1-flash
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} (#15)
- nvidia minimaxai/minimax-m3.1-flash
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#17)
- nvidia moonshotai/kimi-k3.1-pro
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#9)
- nvidia nvidia/nemotron-3-ultra-550b-a55b
  - 1× HTTP 404: {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} (#6)
- nvidia nvidia/nemotron-3.5-bolt-e4b
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#11)
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b
  - 3× rejected: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself (#26, #33, #42)
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#20)
  - 1× rejected: scene 2: "thing:chalkboard" is not in the library or in custom (#23)
  - 1× rejected: too plain: draw a detailed background, middle and foreground with many shapes and several colors (#37)
  - 1× rejected: SyntaxError: Unexpected token ')' (#43)
- nvidia qwen/qwen3.5-397b-a17b
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} (#14)
- nvidia stepfun-ai/step-5-preview
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#7)
- nvidia thinkingmachines/inkling-2-mini
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#18)
- nvidia thinkingmachines/inkling-2-small
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#5, #16)
- nvidia z-ai/glm-5.3-flash
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#2, #19)
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free
  - 1× HTTP 404: {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account 'sxpm0VR-k (#28)
- openrouter particle-ai/particle-1:free
  - 1× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"particle-ai/particle-1:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own l (#48)
- openrouter prime-intellect/intellect-4:free
  - 3× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your  (#39, #41, #45)
- openrouter z-ai/glm-5.3:free
  - 3× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: htt (#29, #32, #36)

## By step, in order of the requests
- **model list**: #1 GET models key 1: replied
- **start check**: #2 glm-5.3-flash key 1: failed → #3 nemotron-3.5-super-vl-120b-a12b key 1: replied → #4 inkling-2-mini key 1: replied → #5 inkling-2-small key 1: failed → #6 nemotron-3-ultra-550b-a55b key 1: HTTP 404 → #7 step-5-preview key 1: failed → #8 qwen4-35b-a3b key 1: replied → #9 kimi-k3.1-pro key 1: failed → #10 nemotron-3.5-lightning-30b-a3b key 1: replied → #11 nemotron-3.5-bolt-e4b key 1: failed → #12 laguna-xs-2.1 key 1: replied → #13 nemotron-3-nano-omni-30b-a3b-reasoning key 1: replied → #14 qwen3.5-397b-a17b key 1: HTTP 410 → #15 deepseek-v4.1-flash key 1: HTTP 410 → #16 inkling-2-small key 1: failed → #17 minimax-m3.1-flash key 1: failed → #18 inkling-2-mini key 1: HTTP 503 → #19 glm-5.3-flash key 1: failed → #20 nemotron-3.5-super-vl-120b-a12b key 1: HTTP 503
- **script**: #21 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **script critic**: #22 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **storyboard**: #23 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #24 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 1**: #25 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 2**: #26 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #45 intellect-4:free openrouter key: HTTP 429 → #47 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 3**: #27 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 4**: #28 nemotron-3-ultra-550b-a55b:free openrouter key: HTTP 404 → #29 glm-5.3:free openrouter key: HTTP 429 → #30 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **picture review**: #31 qwen3.8-27b groq key: accepted → #35 qwen3.8-27b groq key: accepted → #38 qwen3.8-27b groq key: accepted → #44 qwen3.8-27b groq key: accepted → #46 qwen3.8-27b groq key: accepted → #52 qwen3.8-27b groq key: accepted → #54 qwen3.8-27b groq key: accepted → #55 qwen3.8-27b groq key: accepted → #56 qwen3.8-27b groq key: accepted → #58 qwen3.8-27b groq key: accepted → #62 qwen3.8-27b groq key: accepted → #63 qwen3.8-27b groq key: accepted → #64 qwen3.8-27b groq key: accepted → #68 qwen3.8-27b groq key: accepted → #69 qwen3.8-27b groq key: accepted → #70 qwen3.8-27b groq key: accepted
- **scene 5**: #32 glm-5.3:free openrouter key: HTTP 429 → #33 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #48 particle-1:free openrouter key: HTTP 429 → #49 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 6**: #34 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 7**: #36 glm-5.3:free openrouter key: HTTP 429 → #37 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #50 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #57 inkling-2-mini key 1: accepted
- **scene 8**: #39 intellect-4:free openrouter key: HTTP 429 → #40 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 9**: #41 intellect-4:free openrouter key: HTTP 429 → #42 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #51 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 10**: #43 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #53 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 1 rewrite**: #59 nemotron-3.5-super-vl-120b-a12b key 1: accepted → #65 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 3 rewrite**: #60 nemotron-3.5-super-vl-120b-a12b key 2: accepted → #66 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 6 rewrite**: #61 nemotron-3.5-super-vl-120b-a12b key 3: accepted → #67 nemotron-3.5-super-vl-120b-a12b key 3: accepted

## Every problem
- #2 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0002-glm-5.3-flash-start-check.txt`
- #5 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0005-inkling-2-small-start-check.txt`
- #6 start check | nvidia/nemotron-3-ultra-550b-a55b key 1 | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0006-nemotron-3-ultra-550b-a55b-start-check.txt`
- #7 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0007-step-5-preview-start-check.txt`
- #9 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0009-kimi-k3.1-pro-start-check.txt`
- #11 start check | nvidia/nemotron-3.5-bolt-e4b key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0011-nemotron-3.5-bolt-e4b-start-check.txt`
- #14 start check | qwen/qwen3.5-397b-a17b key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} | `requests/0014-qwen3.5-397b-a17b-start-check.txt`
- #15 start check | deepseek-ai/deepseek-v4.1-flash key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} | `requests/0015-deepseek-v4.1-flash-start-check.txt`
- #16 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0016-inkling-2-small-start-check.txt`
- #17 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0017-minimax-m3.1-flash-start-check.txt`
- #18 start check | thinkingmachines/inkling-2-mini key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0018-inkling-2-mini-start-check.txt`
- #19 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0019-glm-5.3-flash-start-check.txt`
- #20 start check | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0020-nemotron-3.5-super-vl-120b-a12b-start-check.txt`
- #23 storyboard | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | storyboard: scene 2: "thing:chalkboard" is not in the library or in custom | `requests/0023-nemotron-3.5-super-vl-120b-a12b-storyboard.txt`
- #26 scene 2 | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 2: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself | `requests/0026-nemotron-3.5-super-vl-120b-a12b-scene-2.txt`
- #28 scene 4 | nvidia/nemotron-3-ultra-550b-a55b:free openrouter key | HTTP 404 | {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'\"}","provider_name":"Nvidia","is_byok":false}},"user_i | `requests/0028-nemotron-3-ultra-550b-a55b-free-scene-4.txt`
- #29 scene 4 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0029-glm-5.3-free-scene-4.txt`
- #32 scene 5 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0032-glm-5.3-free-scene-5.txt`
- #33 scene 5 | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 5: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself | `requests/0033-nemotron-3.5-super-vl-120b-a12b-scene-5.txt`
- #36 scene 7 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0036-glm-5.3-free-scene-7.txt`
- #37 scene 7 | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | scene 7: too plain: draw a detailed background, middle and foreground with many shapes and several colors | `requests/0037-nemotron-3.5-super-vl-120b-a12b-scene-7.txt`
- #39 scene 8 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0039-intellect-4-free-scene-8.txt`
- #41 scene 9 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0041-intellect-4-free-scene-9.txt`
- #42 scene 9 | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | scene 9: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself | `requests/0042-nemotron-3.5-super-vl-120b-a12b-scene-9.txt`
- #43 scene 10 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 10: SyntaxError: Unexpected token ')' | `requests/0043-nemotron-3.5-super-vl-120b-a12b-scene-10.txt`
- #45 scene 2 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0045-intellect-4-free-scene-2.txt`
- #48 scene 5 | particle-ai/particle-1:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"particle-ai/particle-1:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Particle AI","is_by | `requests/0048-particle-1-free-scene-5.txt`
- #50 scene 7 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 7: Error: unknown option "len" in A.fx, it would be ignored. Use a documented option or draw that part yourself | `requests/0050-nemotron-3.5-super-vl-120b-a12b-scene-7.txt`

## Warnings
```
none
```

## End of the log
```
09:51:17 #66 sent | scene 3 rewrite | nvidia | key 2 | nvidia/nemotron-3.5-super-vl-120b-a12b
09:51:17 #67 sent | scene 6 rewrite | nvidia | key 3 | nvidia/nemotron-3.5-super-vl-120b-a12b
09:54:23 #66 ended | HTTP 200 | 185.8 s | 519 reply characters | finish: stop
09:54:23 #66 accepted | scene 3 rewrite
09:54:23 [parallel] accepted: 2 | 519 characters
09:54:23 [review] asking qwen/qwen3.8-27b
09:54:23 #68 sent | picture review | groq | groq key | qwen/qwen3.8-27b
09:54:24 #68 ended | HTTP 200 | 0.9 s | 373 reply characters | finish: stop
09:54:24 #68 accepted | picture review: {"score": 4, "fixes": ["Remove the lab bench and flasks from the first panel to focus on the clocks.", "Ensure the rocket clock is fully visible in the first panel, not cut off by the divider.", "Make the time difference between the Earth and rocket clocks more distinct in all panels
09:55:02 #67 ended | HTTP 200 | 224.5 s | 699 reply characters | finish: stop
09:55:02 #67 accepted | scene 6 rewrite
09:55:02 [parallel] accepted: 5 | 699 characters
09:55:02 [review] asking qwen/qwen3.8-27b
09:55:02 #69 sent | picture review | groq | groq key | qwen/qwen3.8-27b
09:55:02 #69 ended | HTTP 200 | 0.4 s | 244 reply characters | finish: stop
09:55:02 #69 accepted | picture review: {"score": 4, "fixes": ["Replace train with a space station interior or exterior", "Remove the train wheels and tracks", "Make the astronaut clearly on a space station, not a platform", "Add stars or space background instead of train setting"]}
09:55:19 #65 ended | HTTP 200 | 242.0 s | 673 reply characters | finish: stop
09:55:19 #65 accepted | scene 1 rewrite
09:55:19 [parallel] accepted: 0 | 673 characters
09:55:19 [parallel] scene 3 score 4.0 | Remove the lab bench and flasks from the first panel to focus on the clocks.; Ensure the rocket clock is fully visible in the first panel, not cut off by the divider.; Make the time difference between
09:55:19 [parallel] scene 6 score 4.0 | Replace train with a space station interior or exterior; Remove the train wheels and tracks; Make the astronaut clearly on a space station, not a platform; Add stars or space background instead of tra
09:55:40 [review] asking qwen/qwen3.8-27b
09:55:40 #70 sent | picture review | groq | groq key | qwen/qwen3.8-27b
09:55:41 #70 ended | HTTP 200 | 0.6 s | 279 reply characters | finish: stop
09:55:41 #70 REJECTED | not readable JSON: no readable JSON object in the answer; reply with one JSON object only
09:55:41 #70 accepted | picture review: {"score": "7"}
09:55:41 [parallel] scene 1 score 7.0 | 
09:55:41 [library] library used in 10 of 10 scenes as written | places 10, people 7, animals 0, objects 21, effects 8
09:55:41 [parallel] ready: तेज़ space travel पर समय धीमा क्यों चलता है? | 37 min
09:55:42 [quality] scene 1 score 7.0
09:55:42 [quality] scene 2 score 8.0
09:55:42 [quality] scene 3 score 4.0
09:55:42 [quality] scene 4 score 7.0
09:55:42 [quality] scene 5 score 8.0
09:55:42 [quality] scene 6 score 4.0
09:55:42 [quality] scene 7 score 8.0
09:55:42 [quality] scene 8 score 7.0
09:55:42 [quality] scene 9 score 7.0
09:55:42 [quality] scene 10 score 8.0
09:55:42 [quality] review passed | 10 of 10 scenes seen
```
