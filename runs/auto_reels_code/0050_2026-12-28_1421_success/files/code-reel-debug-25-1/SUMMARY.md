# Code reel debug
Run 25, attempt 1, commit 7651a1ed
67 requests, 24 with a problem

## By model
- groq qwen/qwen3.8-27b: 17 requests (17 accepted), 0 empty or cut off, average 1 s
- nvidia GET models: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia deepseek-ai/deepseek-v4.1-flash: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia minimaxai/minimax-m3.1-flash: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia moonshotai/kimi-k3.1-pro: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3-ultra-550b-a55b: 1 requests (1 HTTP 404), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-bolt-e4b: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3.5-lightning-30b-a3b: 1 requests (1 replied), 0 empty or cut off, average 1 s
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b: 23 requests (1 HTTP 503, 17 accepted, 4 rejected, 1 replied), 0 empty or cut off, average 184 s
- nvidia poolside/laguna-xs-2.1: 1 requests (1 replied), 0 empty or cut off, average 1 s
- nvidia qwen/qwen3.5-397b-a17b: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia qwen/qwen4-35b-a3b: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia stepfun-ai/step-5-preview: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia thinkingmachines/inkling-2-mini: 3 requests (1 HTTP 503, 1 accepted, 1 replied), 0 empty or cut off, average 38 s
- nvidia thinkingmachines/inkling-2-small: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia z-ai/glm-5.3-flash: 2 requests (2 failed), 0 empty or cut off, average 90 s
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free: 1 requests (1 HTTP 404), 0 empty or cut off, average 0 s
- openrouter prime-intellect/intellect-4:free: 4 requests (2 HTTP 429, 2 accepted), 0 empty or cut off, average 23 s
- openrouter z-ai/glm-5.3:free: 3 requests (3 HTTP 429), 0 empty or cut off, average 1 s

## Top failure reasons by model
- nvidia deepseek-ai/deepseek-v4.1-flash
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} (#14)
- nvidia minimaxai/minimax-m3.1-flash
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#17)
- nvidia moonshotai/kimi-k3.1-pro
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#6)
- nvidia nvidia/nemotron-3-ultra-550b-a55b
  - 1× HTTP 404: {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} (#5)
- nvidia nvidia/nemotron-3.5-bolt-e4b
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#11)
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b
  - 3× rejected: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself (#37, #41, #44)
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#20)
  - 1× rejected: SyntaxError: Unexpected token ')' (#45)
- nvidia qwen/qwen3.5-397b-a17b
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} (#18)
- nvidia qwen/qwen4-35b-a3b
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#9)
- nvidia stepfun-ai/step-5-preview
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#8)
- nvidia thinkingmachines/inkling-2-mini
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#19)
- nvidia thinkingmachines/inkling-2-small
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#7, #16)
- nvidia z-ai/glm-5.3-flash
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#2, #15)
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free
  - 1× HTTP 404: {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account 'sxpm0VR-k (#31)
- openrouter prime-intellect/intellect-4:free
  - 2× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your  (#58, #60)
- openrouter z-ai/glm-5.3:free
  - 3× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: htt (#32, #38, #40)

## By step, in order of the requests
- **model list**: #1 GET models key 1: replied
- **start check**: #2 glm-5.3-flash key 1: failed → #3 nemotron-3.5-super-vl-120b-a12b key 1: replied → #4 inkling-2-mini key 1: replied → #5 nemotron-3-ultra-550b-a55b key 1: HTTP 404 → #6 kimi-k3.1-pro key 1: failed → #7 inkling-2-small key 1: failed → #8 step-5-preview key 1: failed → #9 qwen4-35b-a3b key 1: failed → #10 nemotron-3.5-lightning-30b-a3b key 1: replied → #11 nemotron-3.5-bolt-e4b key 1: failed → #12 laguna-xs-2.1 key 1: replied → #13 nemotron-3-nano-omni-30b-a3b-reasoning key 1: replied → #14 deepseek-v4.1-flash key 1: HTTP 410 → #15 glm-5.3-flash key 1: failed → #16 inkling-2-small key 1: failed → #17 minimax-m3.1-flash key 1: failed → #18 qwen3.5-397b-a17b key 1: HTTP 410 → #19 inkling-2-mini key 1: HTTP 503 → #20 nemotron-3.5-super-vl-120b-a12b key 1: HTTP 503
- **script**: #21 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **script critic**: #22 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **storyboard**: #23 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **kit**: #24 nemotron-3.5-super-vl-120b-a12b key 1: accepted → #26 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **picture review**: #25 qwen3.8-27b groq key: accepted → #27 qwen3.8-27b groq key: accepted → #33 qwen3.8-27b groq key: accepted → #36 qwen3.8-27b groq key: accepted → #39 qwen3.8-27b groq key: accepted → #42 qwen3.8-27b groq key: accepted → #46 qwen3.8-27b groq key: accepted → #47 qwen3.8-27b groq key: accepted → #50 qwen3.8-27b groq key: accepted → #51 qwen3.8-27b groq key: accepted → #53 qwen3.8-27b groq key: accepted → #59 qwen3.8-27b groq key: accepted → #61 qwen3.8-27b groq key: accepted → #63 qwen3.8-27b groq key: accepted → #64 qwen3.8-27b groq key: accepted → #65 qwen3.8-27b groq key: accepted → #67 qwen3.8-27b groq key: accepted
- **scene 1**: #28 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 2**: #29 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 3**: #30 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 4**: #31 nemotron-3-ultra-550b-a55b:free openrouter key: HTTP 404 → #32 glm-5.3:free openrouter key: HTTP 429 → #34 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 5**: #35 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 6**: #37 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #45 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #52 inkling-2-mini key 1: accepted
- **scene 7**: #38 glm-5.3:free openrouter key: HTTP 429 → #40 glm-5.3:free openrouter key: HTTP 429 → #41 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #49 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 8**: #43 intellect-4:free openrouter key: accepted
- **scene 9**: #44 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #48 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 5 rewrite**: #54 nemotron-3.5-super-vl-120b-a12b key 1: accepted → #66 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 1 rewrite**: #55 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 8 rewrite**: #56 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 6 rewrite**: #57 intellect-4:free openrouter key: accepted
- **scene 7 rewrite**: #58 intellect-4:free openrouter key: HTTP 429 → #60 intellect-4:free openrouter key: HTTP 429 → #62 nemotron-3.5-super-vl-120b-a12b key 2: accepted

## Every problem
- #2 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0002-glm-5.3-flash-start-check.txt`
- #5 start check | nvidia/nemotron-3-ultra-550b-a55b key 1 | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0005-nemotron-3-ultra-550b-a55b-start-check.txt`
- #6 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0006-kimi-k3.1-pro-start-check.txt`
- #7 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0007-inkling-2-small-start-check.txt`
- #8 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0008-step-5-preview-start-check.txt`
- #9 start check | qwen/qwen4-35b-a3b key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0009-qwen4-35b-a3b-start-check.txt`
- #11 start check | nvidia/nemotron-3.5-bolt-e4b key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0011-nemotron-3.5-bolt-e4b-start-check.txt`
- #14 start check | deepseek-ai/deepseek-v4.1-flash key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} | `requests/0014-deepseek-v4.1-flash-start-check.txt`
- #15 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0015-glm-5.3-flash-start-check.txt`
- #16 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0016-inkling-2-small-start-check.txt`
- #17 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0017-minimax-m3.1-flash-start-check.txt`
- #18 start check | qwen/qwen3.5-397b-a17b key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} | `requests/0018-qwen3.5-397b-a17b-start-check.txt`
- #19 start check | thinkingmachines/inkling-2-mini key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0019-inkling-2-mini-start-check.txt`
- #20 start check | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0020-nemotron-3.5-super-vl-120b-a12b-start-check.txt`
- #31 scene 4 | nvidia/nemotron-3-ultra-550b-a55b:free openrouter key | HTTP 404 | {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'\"}","provider_name":"Nvidia","is_byok":false}},"user_i | `requests/0031-nemotron-3-ultra-550b-a55b-free-scene-4.txt`
- #32 scene 4 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0032-glm-5.3-free-scene-4.txt`
- #37 scene 6 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 6: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself | `requests/0037-nemotron-3.5-super-vl-120b-a12b-scene-6.txt`
- #38 scene 7 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0038-glm-5.3-free-scene-7.txt`
- #40 scene 7 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0040-glm-5.3-free-scene-7.txt`
- #41 scene 7 | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 7: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself | `requests/0041-nemotron-3.5-super-vl-120b-a12b-scene-7.txt`
- #44 scene 9 | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | scene 9: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself | `requests/0044-nemotron-3.5-super-vl-120b-a12b-scene-9.txt`
- #45 scene 6 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 6: SyntaxError: Unexpected token ')' | `requests/0045-nemotron-3.5-super-vl-120b-a12b-scene-6.txt`
- #58 scene 7 rewrite | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0058-intellect-4-free-scene-7-rewrite.txt`
- #60 scene 7 rewrite | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0060-intellect-4-free-scene-7-rewrite.txt`

## Warnings
```
none
```

## End of the log
```
09:29:17 #54 accepted | scene 5 rewrite
09:29:17 [parallel] accepted: 4 | 964 characters
09:29:17 [review] asking qwen/qwen3.8-27b
09:29:17 #64 sent | picture review | groq | groq key | qwen/qwen3.8-27b
09:29:18 #64 ended | HTTP 200 | 0.9 s | 314 reply characters | finish: stop
09:29:18 #64 accepted | picture review: {"score": 3, "fixes": ["Replace the abstract stick figure with a clear human leg and foot.", "Draw the tendon as a distinct, elastic band stretching over the heel.", "Show the tendon visibly compressing and then releasing across the frames.", "Remove the distracting room background t
09:30:14 #62 ended | HTTP 200 | 232.5 s | 901 reply characters | finish: stop
09:30:14 #62 accepted | scene 7 rewrite
09:30:14 [parallel] accepted: 6 | 901 characters
09:30:14 [review] asking qwen/qwen3.8-27b
09:30:14 #65 sent | picture review | groq | groq key | qwen/qwen3.8-27b
09:30:14 [parallel] scene 6 score 4.0 | Move the white line to the back of the neck, not the front of the face.; Change the label to 'सिर के पीछे का ligament' to match the narration.; Make the character's running pose more dynamic with clea
09:30:14 [parallel] scene 1 score 4.0 | Animate the horse moving ahead of the boy in the first frame to show speed.; Show the horse stationary and the boy moving past it in the final frame.; Add motion lines behind the horse in the start fr
09:30:14 [parallel] scene 8 score 4.0 | Make the human clearly walking (change leg positions) in the final frame, not standing still.; Show the animal fully collapsed on the ground in the final frame, not just tilted.; Ensure the animal's b
09:30:14 [parallel] scene 5 score 3.0 | Replace the abstract stick figure with a clear human leg and foot.; Draw the tendon as a distinct, elastic band stretching over the heel.; Show the tendon visibly compressing and then releasing across
09:30:15 #65 ended | HTTP 200 | 0.7 s | 389 reply characters | finish: stop
09:30:15 #65 accepted | picture review: {"score": 5, "fixes": ["Make the human figure run with a forward-leaning posture and moving legs in all frames.", "Show the animal running away in the first frame, not standing still.", "Depict the animal collapsing on the ground in the final frame to show exhaustion.", "Add motion l
09:30:15 [parallel] scene 7 score 5.0 | Make the human figure run with a forward-leaning posture and moving legs in all frames.; Show the animal running away in the first frame, not standing still.; Depict the animal collapsing on the groun
09:30:15 [parallel] 4 | nvidia/nemotron-3.5-super-vl-120b-a12b
09:30:15 #66 sent | scene 5 rewrite | nvidia | key 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
09:34:12 #66 ended | HTTP 200 | 237.4 s | 946 reply characters | finish: stop
09:34:12 #66 accepted | scene 5 rewrite
09:34:12 [parallel] accepted: 4 | 946 characters
09:34:12 [review] asking qwen/qwen3.8-27b
09:34:12 #67 sent | picture review | groq | groq key | qwen/qwen3.8-27b
09:34:13 #67 ended | HTTP 200 | 0.5 s | 328 reply characters | finish: stop
09:34:13 #67 accepted | picture review: {"score": 2, "fixes": ["Draw a leg close-up showing the Achilles tendon stretching and recoiling.", "Add a visual metaphor like a coiled spring or rubber band at the heel.", "Animate the character jumping to show the energy storage and return.", "Remove the static standing pose; show
09:34:13 [parallel] scene 5 score 2.0 | Draw a leg close-up showing the Achilles tendon stretching and recoiling.; Add a visual metaphor like a coiled spring or rubber band at the heel.; Animate the character jumping to show the energy stor
09:34:13 [library] library used in 9 of 9 scenes as written | places 9, people 7, animals 4, objects 1, effects 6
09:34:13 [parallel] ready: लंबी दौड़ में इंसान घोड़े से तेज कैसे | 40 min
09:34:13 [quality] scene 1 score 4.0
09:34:13 [quality] scene 2 score 8.0
09:34:14 [quality] scene 3 score 7.0
09:34:14 [quality] scene 4 score 7.0
09:34:14 [quality] scene 5 score 3.0
09:34:14 [quality] scene 6 score 4.0
09:34:14 [quality] scene 7 score 5.0
09:34:14 [quality] scene 8 score 4.0
09:34:14 [quality] scene 9 score 7.0
09:34:14 [quality] review passed | 9 of 9 scenes seen
```
