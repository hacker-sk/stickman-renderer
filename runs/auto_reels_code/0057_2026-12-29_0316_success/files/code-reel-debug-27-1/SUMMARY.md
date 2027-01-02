# Code reel debug
Run 27, attempt 1, commit 0be4830c
75 requests, 24 with a problem

## By model
- groq qwen/qwen3.8-27b: 20 requests (20 accepted), 0 empty or cut off, average 1 s
- nvidia GET models: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia deepseek-ai/deepseek-v4.1-flash: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia minimaxai/minimax-m3.1-flash: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia moonshotai/kimi-k3.1-pro: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3-ultra-550b-a55b: 1 requests (1 HTTP 404), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-bolt-e4b: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3.5-lightning-30b-a3b: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b: 4 requests (1 HTTP 503, 2 accepted, 1 replied), 0 empty or cut off, average 67 s
- nvidia poolside/laguna-xs-2.1: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia qwen/qwen3.5-397b-a17b: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia qwen/qwen4-35b-a3b: 1 requests (1 replied), 0 empty or cut off, average 80 s
- nvidia stepfun-ai/step-5-preview: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia thinkingmachines/inkling-2-mini: 2 requests (1 HTTP 503, 1 replied), 0 empty or cut off, average 1 s
- nvidia thinkingmachines/inkling-2-small: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia z-ai/glm-5.3-flash: 27 requests (20 accepted, 1 failed, 5 rejected, 1 replied), 4 empty or cut off, average 262 s
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free: 1 requests (1 HTTP 404), 0 empty or cut off, average 0 s
- openrouter particle-ai/particle-1:free: 1 requests (1 accepted), 0 empty or cut off, average 51 s
- openrouter prime-intellect/intellect-4:free: 3 requests (3 HTTP 429), 0 empty or cut off, average 0 s
- openrouter z-ai/glm-5.3:free: 3 requests (3 HTTP 429), 0 empty or cut off, average 1 s

## Top failure reasons by model
- nvidia deepseek-ai/deepseek-v4.1-flash
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} (#11)
- nvidia minimaxai/minimax-m3.1-flash
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#8)
- nvidia moonshotai/kimi-k3.1-pro
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#9)
- nvidia nvidia/nemotron-3-ultra-550b-a55b
  - 1× HTTP 404: {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} (#7)
- nvidia nvidia/nemotron-3.5-bolt-e4b
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#10)
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#15)
- nvidia qwen/qwen3.5-397b-a17b
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} (#16)
- nvidia stepfun-ai/step-5-preview
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#13)
- nvidia thinkingmachines/inkling-2-mini
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#20)
- nvidia thinkingmachines/inkling-2-small
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#5, #14)
- nvidia z-ai/glm-5.3-flash
  - 3× rejected [EMPTY reply, only thinking came; CUT OFF at the size limit]: code must be 100 to 12000 characters (#25, #66, #72)
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#18)
  - 1× rejected: SyntaxError: Unexpected token ')' (#24)
  - 1× rejected [CUT OFF at the size limit]: code must be 100 to 12000 characters (#68)
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free
  - 1× HTTP 404: {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account 'sxpm0VR-k (#33)
- openrouter prime-intellect/intellect-4:free
  - 3× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your  (#43, #46, #49)
- openrouter z-ai/glm-5.3:free
  - 3× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: htt (#34, #37, #40)

## By step, in order of the requests
- **model list**: #1 GET models key 1: replied
- **start check**: #2 glm-5.3-flash key 1: replied → #3 nemotron-3.5-super-vl-120b-a12b key 1: replied → #4 inkling-2-mini key 1: replied → #5 inkling-2-small key 1: failed → #6 qwen4-35b-a3b key 1: replied → #7 nemotron-3-ultra-550b-a55b key 1: HTTP 404 → #8 minimax-m3.1-flash key 1: failed → #9 kimi-k3.1-pro key 1: failed → #10 nemotron-3.5-bolt-e4b key 1: failed → #11 deepseek-v4.1-flash key 1: HTTP 410 → #12 nemotron-3.5-lightning-30b-a3b key 1: replied → #13 step-5-preview key 1: failed → #14 inkling-2-small key 1: failed → #15 nemotron-3.5-super-vl-120b-a12b key 1: HTTP 503 → #16 qwen3.5-397b-a17b key 1: HTTP 410 → #17 laguna-xs-2.1 key 1: replied → #18 glm-5.3-flash key 1: failed → #19 nemotron-3-nano-omni-30b-a3b-reasoning key 1: replied → #20 inkling-2-mini key 1: HTTP 503
- **script**: #21 glm-5.3-flash key 1: accepted
- **script critic**: #22 glm-5.3-flash key 1: accepted
- **storyboard**: #23 glm-5.3-flash key 1: accepted
- **kit**: #24 glm-5.3-flash key 1: rejected → #25 glm-5.3-flash key 1: rejected [EMPTY reply, only thinking came; CUT OFF at the size limit] → #26 nemotron-3.5-super-vl-120b-a12b key 1: accepted → #28 glm-5.3-flash key 1: accepted
- **picture review**: #27 qwen3.8-27b groq key: accepted → #29 qwen3.8-27b groq key: accepted → #36 qwen3.8-27b groq key: accepted → #39 qwen3.8-27b groq key: accepted → #42 qwen3.8-27b groq key: accepted → #45 qwen3.8-27b groq key: accepted → #47 qwen3.8-27b groq key: accepted → #51 qwen3.8-27b groq key: accepted → #53 qwen3.8-27b groq key: accepted → #56 qwen3.8-27b groq key: accepted → #57 qwen3.8-27b groq key: accepted → #58 qwen3.8-27b groq key: accepted → #59 qwen3.8-27b groq key: accepted → #60 qwen3.8-27b groq key: accepted → #65 qwen3.8-27b groq key: accepted → #67 qwen3.8-27b groq key: accepted → #69 qwen3.8-27b groq key: accepted → #70 qwen3.8-27b groq key: accepted → #73 qwen3.8-27b groq key: accepted → #75 qwen3.8-27b groq key: accepted
- **scene 1**: #30 glm-5.3-flash key 1: accepted
- **scene 2**: #31 glm-5.3-flash key 2: accepted
- **scene 3**: #32 glm-5.3-flash key 3: accepted
- **scene 4**: #33 nemotron-3-ultra-550b-a55b:free openrouter key: HTTP 404 → #34 glm-5.3:free openrouter key: HTTP 429 → #35 glm-5.3-flash key 2: accepted
- **scene 5**: #37 glm-5.3:free openrouter key: HTTP 429 → #38 glm-5.3-flash key 1: accepted
- **scene 6**: #40 glm-5.3:free openrouter key: HTTP 429 → #41 glm-5.3-flash key 3: accepted
- **scene 7**: #43 intellect-4:free openrouter key: HTTP 429 → #44 glm-5.3-flash key 2: accepted
- **scene 8**: #46 intellect-4:free openrouter key: HTTP 429 → #48 glm-5.3-flash key 1: accepted
- **scene 9**: #49 intellect-4:free openrouter key: HTTP 429 → #50 glm-5.3-flash key 3: accepted
- **scene 10**: #52 glm-5.3-flash key 2: accepted
- **scene 11**: #54 particle-1:free openrouter key: accepted
- **scene 12**: #55 glm-5.3-flash key 1: accepted
- **scene 3 rewrite**: #61 glm-5.3-flash key 1: accepted
- **scene 1 rewrite**: #62 glm-5.3-flash key 2: accepted
- **scene 7 rewrite**: #63 glm-5.3-flash key 3: accepted
- **scene 8 rewrite**: #64 glm-5.3-flash key 2: accepted
- **scene 4 rewrite**: #66 glm-5.3-flash key 3: rejected [EMPTY reply, only thinking came; CUT OFF at the size limit] → #71 glm-5.3-flash key 1: accepted
- **scene 11 rewrite**: #68 glm-5.3-flash key 2: rejected [CUT OFF at the size limit] → #72 glm-5.3-flash key 2: rejected [EMPTY reply, only thinking came; CUT OFF at the size limit] → #74 nemotron-3.5-super-vl-120b-a12b key 1: accepted

## Every problem
- #5 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0005-inkling-2-small-start-check.txt`
- #7 start check | nvidia/nemotron-3-ultra-550b-a55b key 1 | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0007-nemotron-3-ultra-550b-a55b-start-check.txt`
- #8 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0008-minimax-m3.1-flash-start-check.txt`
- #9 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0009-kimi-k3.1-pro-start-check.txt`
- #10 start check | nvidia/nemotron-3.5-bolt-e4b key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0010-nemotron-3.5-bolt-e4b-start-check.txt`
- #11 start check | deepseek-ai/deepseek-v4.1-flash key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} | `requests/0011-deepseek-v4.1-flash-start-check.txt`
- #13 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0013-step-5-preview-start-check.txt`
- #14 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0014-inkling-2-small-start-check.txt`
- #15 start check | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0015-nemotron-3.5-super-vl-120b-a12b-start-check.txt`
- #16 start check | qwen/qwen3.5-397b-a17b key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} | `requests/0016-qwen3.5-397b-a17b-start-check.txt`
- #18 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0018-glm-5.3-flash-start-check.txt`
- #20 start check | thinkingmachines/inkling-2-mini key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0020-inkling-2-mini-start-check.txt`
- #24 kit | z-ai/glm-5.3-flash key 1 | rejected | kit: SyntaxError: Unexpected token ')' | `requests/0024-glm-5.3-flash-kit.txt`
- #25 kit | z-ai/glm-5.3-flash key 1 | rejected [EMPTY reply, only thinking came; CUT OFF at the size limit] | kit: code must be 100 to 12000 characters | `requests/0025-glm-5.3-flash-kit.txt`
- #33 scene 4 | nvidia/nemotron-3-ultra-550b-a55b:free openrouter key | HTTP 404 | {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'\"}","provider_name":"Nvidia","is_byok":false}},"user_i | `requests/0033-nemotron-3-ultra-550b-a55b-free-scene-4.txt`
- #34 scene 4 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0034-glm-5.3-free-scene-4.txt`
- #37 scene 5 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0037-glm-5.3-free-scene-5.txt`
- #40 scene 6 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0040-glm-5.3-free-scene-6.txt`
- #43 scene 7 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0043-intellect-4-free-scene-7.txt`
- #46 scene 8 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0046-intellect-4-free-scene-8.txt`
- #49 scene 9 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0049-intellect-4-free-scene-9.txt`
- #66 scene 4 rewrite | z-ai/glm-5.3-flash key 3 | rejected [EMPTY reply, only thinking came; CUT OFF at the size limit] | scene 4 rewrite: code must be 100 to 12000 characters | `requests/0066-glm-5.3-flash-scene-4-rewrite.txt`
- #68 scene 11 rewrite | z-ai/glm-5.3-flash key 2 | rejected [CUT OFF at the size limit] | scene 11 rewrite: code must be 100 to 12000 characters | `requests/0068-glm-5.3-flash-scene-11-rewrite.txt`
- #72 scene 11 rewrite | z-ai/glm-5.3-flash key 2 | rejected [EMPTY reply, only thinking came; CUT OFF at the size limit] | scene 11 rewrite: code must be 100 to 12000 characters | `requests/0072-glm-5.3-flash-scene-11-rewrite.txt`

## Warnings
```
none
```

## End of the log
```
22:49:39 #71 accepted | scene 4 rewrite
22:49:39 [parallel] accepted: 3 | 1514 characters
22:49:39 [review] asking qwen/qwen3.8-27b
22:49:39 #73 sent | picture review | groq | groq key | qwen/qwen3.8-27b
22:49:39 #73 ended | HTTP 200 | 0.6 s | 371 reply characters | finish: stop
22:49:39 #73 accepted | picture review: {"score": 7, "fixes": ["Make the egg shape more distinct from the background circle in the first two frames.", "Add a subtle crack or highlight to the shell in the middle frame to hint at the reveal.", "Ensure the 'shell का राज़' text is fully visible and not cut off at the top edge.
22:56:11 #72 ended | HTTP 200 | 483.3 s | 0 reply characters | finish: length | FLAG: EMPTY reply, only thinking came; CUT OFF at the size limit
22:56:11 #72 REJECTED | scene 11 rewrite: code must be 100 to 12000 characters
22:56:11 [parallel] rejected: 10 | code must be 100 to 12000 characters
22:56:11 [nvidia] 1 piece(s) still missing: trying the next model
22:56:11 [parallel] 10 | nvidia/nemotron-3.5-super-vl-120b-a12b
22:56:11 #74 sent | scene 11 rewrite | nvidia | key 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
22:58:14 #74 ended | HTTP 200 | 122.5 s | 733 reply characters | finish: stop
22:58:14 #74 accepted | scene 11 rewrite
22:58:14 [parallel] accepted: 10 | 733 characters
22:58:14 [review] asking qwen/qwen3.8-27b
22:58:14 #75 sent | picture review | groq | groq key | qwen/qwen3.8-27b
22:58:14 [parallel] scene 1 score 4.0 | Add a glass of water next to the egg in all frames; Show the egg being placed into the water in the middle frame; Show the egg floating (bad) or sinking (good) in the end frame; Remove the red questio
22:58:14 [parallel] scene 7 score 8.0 | Make the shell pores (exit points) more distinct so moisture clearly comes from them; Increase the size and opacity of the moisture particles for better visibility; Add a subtle color change to the sh
22:58:14 [parallel] scene 8 score 7.0 | Make the air pocket visibly expand in size across frames, not just change the bar percentage.; Remove the overlapping dark bars that obscure the egg's center and the 'हवा' label.; Ensure the 'हवा अंदर
22:58:14 [parallel] scene 3 score 4.0 | Make the floating egg clearly break the water surface line, not just sit on top.; Add a visible water level line to distinguish surface from bottom.; Ensure the bottom egg is fully submerged, not just
22:58:14 [parallel] scene 4 score 7.0 | Make the egg shape more distinct from the background circle in the first two frames.; Add a subtle crack or highlight to the shell in the middle frame to hint at the reveal.; Ensure the 'shell का राज़
22:58:15 #75 ended | HTTP 200 | 1.0 s | 384 reply characters | finish: stop
22:58:15 #75 accepted | picture review: {"score": 7, "fixes": ["Make the egg clearly standing upright on the bowl bottom in the final frame, not floating.", "Remove the small yellow dot below the egg in the final frame as it is unclear.", "Ensure the egg's position change from floating to standing is more distinct across f
22:58:15 [parallel] scene 11 score 7.0 | Make the egg clearly standing upright on the bowl bottom in the final frame, not floating.; Remove the small yellow dot below the egg in the final frame as it is unclear.; Ensure the egg's position ch
22:58:15 [library] library used in 12 of 12 scenes as written | places 12, people 0, animals 0, objects 12, effects 25
22:58:15 [parallel] ready: अंडे का Float Test — तोड़े बिना पहचानिए | 69 min
22:58:15 [quality] scene 1 score 4.0
22:58:15 [quality] scene 2 score 8.0
22:58:15 [quality] scene 3 score 4.0
22:58:15 [quality] scene 4 score 7.0
22:58:15 [quality] scene 5 score 8.0
22:58:16 [quality] scene 6 score 6.0
22:58:16 [quality] scene 7 score 8.0
22:58:16 [quality] scene 8 score 7.0
22:58:16 [quality] scene 9 score 8.0
22:58:16 [quality] scene 10 score 7.0
22:58:16 [quality] scene 11 score 7.0
22:58:16 [quality] scene 12 score 5.0
22:58:16 [quality] review passed | 12 of 12 scenes seen
```
