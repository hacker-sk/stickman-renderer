# Code reel debug
Run 29, attempt 1, commit 01ddf27c
66 requests, 22 with a problem

## By model
- groq qwen/qwen3.8-27b: 17 requests (17 accepted), 0 empty or cut off, average 1 s
- nvidia GET models: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia deepseek-ai/deepseek-v4.1-flash: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia minimaxai/minimax-m3.1-flash: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia moonshotai/kimi-k3.1-pro: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3-ultra-550b-a55b: 1 requests (1 HTTP 404), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-bolt-e4b: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3.5-lightning-30b-a3b: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b: 23 requests (1 HTTP 503, 19 accepted, 2 rejected, 1 replied), 0 empty or cut off, average 106 s
- nvidia poolside/laguna-xs-2.1: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia qwen/qwen3.5-397b-a17b: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia qwen/qwen4-35b-a3b: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia stepfun-ai/step-5-preview: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia thinkingmachines/inkling-2-mini: 2 requests (1 HTTP 503, 1 replied), 0 empty or cut off, average 1 s
- nvidia thinkingmachines/inkling-2-small: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia z-ai/glm-5.3-flash: 2 requests (2 failed), 0 empty or cut off, average 90 s
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free: 1 requests (1 HTTP 404), 0 empty or cut off, average 0 s
- openrouter particle-ai/particle-1:free: 1 requests (1 accepted), 0 empty or cut off, average 49 s
- openrouter prime-intellect/intellect-4:free: 3 requests (3 HTTP 429), 0 empty or cut off, average 0 s
- openrouter z-ai/glm-5.3:free: 3 requests (3 HTTP 429), 0 empty or cut off, average 1 s

## Top failure reasons by model
- nvidia deepseek-ai/deepseek-v4.1-flash
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} (#13)
- nvidia minimaxai/minimax-m3.1-flash
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#9)
- nvidia moonshotai/kimi-k3.1-pro
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#7)
- nvidia nvidia/nemotron-3-ultra-550b-a55b
  - 1× HTTP 404: {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} (#6)
- nvidia nvidia/nemotron-3.5-bolt-e4b
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#10)
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#14)
  - 1× rejected: Error: unknown thing "log". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier te (#51)
  - 1× rejected: Error: unknown fx "crystal". Use one of: wiring rain snow fireflies leaves bubbles confetti smoke fire sparkle burst ripples speed ray arrow mark tag say think zoom split bars count timeline ring cross zzz note (#59)
- nvidia qwen/qwen3.5-397b-a17b
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} (#16)
- nvidia stepfun-ai/step-5-preview
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#15)
- nvidia thinkingmachines/inkling-2-mini
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#18)
- nvidia thinkingmachines/inkling-2-small
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#5, #19)
- nvidia z-ai/glm-5.3-flash
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#2, #17)
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free
  - 1× HTTP 404: {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account 'sxpm0VR-k (#27)
- openrouter prime-intellect/intellect-4:free
  - 3× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your  (#44, #54, #55)
- openrouter z-ai/glm-5.3:free
  - 3× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: htt (#31, #33, #39)

## By step, in order of the requests
- **model list**: #1 GET models key 1: replied
- **start check**: #2 glm-5.3-flash key 1: failed → #3 nemotron-3.5-super-vl-120b-a12b key 1: replied → #4 inkling-2-mini key 1: replied → #5 inkling-2-small key 1: failed → #6 nemotron-3-ultra-550b-a55b key 1: HTTP 404 → #7 kimi-k3.1-pro key 1: failed → #8 nemotron-3.5-lightning-30b-a3b key 1: replied → #9 minimax-m3.1-flash key 1: failed → #10 nemotron-3.5-bolt-e4b key 1: failed → #11 laguna-xs-2.1 key 1: replied → #12 nemotron-3-nano-omni-30b-a3b-reasoning key 1: replied → #13 deepseek-v4.1-flash key 1: HTTP 410 → #14 nemotron-3.5-super-vl-120b-a12b key 1: HTTP 503 → #15 step-5-preview key 1: failed → #16 qwen3.5-397b-a17b key 1: HTTP 410 → #17 glm-5.3-flash key 1: failed → #18 inkling-2-mini key 1: HTTP 503 → #19 inkling-2-small key 1: failed → #20 qwen4-35b-a3b key 1: replied
- **script**: #21 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **script critic**: #22 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **storyboard**: #23 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 1**: #24 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 2**: #25 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 3**: #26 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 4**: #27 nemotron-3-ultra-550b-a55b:free openrouter key: HTTP 404 → #28 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **picture review**: #29 qwen3.8-27b groq key: accepted → #32 qwen3.8-27b groq key: accepted → #35 qwen3.8-27b groq key: accepted → #38 qwen3.8-27b groq key: accepted → #40 qwen3.8-27b groq key: accepted → #43 qwen3.8-27b groq key: accepted → #46 qwen3.8-27b groq key: accepted → #47 qwen3.8-27b groq key: accepted → #48 qwen3.8-27b groq key: accepted → #49 qwen3.8-27b groq key: accepted → #50 qwen3.8-27b groq key: accepted → #58 qwen3.8-27b groq key: accepted → #60 qwen3.8-27b groq key: accepted → #62 qwen3.8-27b groq key: accepted → #64 qwen3.8-27b groq key: accepted → #65 qwen3.8-27b groq key: accepted → #66 qwen3.8-27b groq key: accepted
- **scene 5**: #30 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 6**: #31 glm-5.3:free openrouter key: HTTP 429 → #33 glm-5.3:free openrouter key: HTTP 429 → #34 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 7**: #36 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 8**: #37 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 9**: #39 glm-5.3:free openrouter key: HTTP 429 → #41 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 10**: #42 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 11**: #44 intellect-4:free openrouter key: HTTP 429 → #45 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 6 rewrite**: #51 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #61 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 1 rewrite**: #52 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 2 rewrite**: #53 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 9 rewrite**: #54 intellect-4:free openrouter key: HTTP 429 → #55 intellect-4:free openrouter key: HTTP 429 → #56 particle-1:free openrouter key: accepted
- **scene 11 rewrite**: #57 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 3 rewrite**: #59 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #63 nemotron-3.5-super-vl-120b-a12b key 2: accepted

## Every problem
- #2 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0002-glm-5.3-flash-start-check.txt`
- #5 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0005-inkling-2-small-start-check.txt`
- #6 start check | nvidia/nemotron-3-ultra-550b-a55b key 1 | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0006-nemotron-3-ultra-550b-a55b-start-check.txt`
- #7 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0007-kimi-k3.1-pro-start-check.txt`
- #9 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0009-minimax-m3.1-flash-start-check.txt`
- #10 start check | nvidia/nemotron-3.5-bolt-e4b key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0010-nemotron-3.5-bolt-e4b-start-check.txt`
- #13 start check | deepseek-ai/deepseek-v4.1-flash key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} | `requests/0013-deepseek-v4.1-flash-start-check.txt`
- #14 start check | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0014-nemotron-3.5-super-vl-120b-a12b-start-check.txt`
- #15 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0015-step-5-preview-start-check.txt`
- #16 start check | qwen/qwen3.5-397b-a17b key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} | `requests/0016-qwen3.5-397b-a17b-start-check.txt`
- #17 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0017-glm-5.3-flash-start-check.txt`
- #18 start check | thinkingmachines/inkling-2-mini key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0018-inkling-2-mini-start-check.txt`
- #19 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0019-inkling-2-small-start-check.txt`
- #27 scene 4 | nvidia/nemotron-3-ultra-550b-a55b:free openrouter key | HTTP 404 | {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'\"}","provider_name":"Nvidia","is_byok":false}},"user_i | `requests/0027-nemotron-3-ultra-550b-a55b-free-scene-4.txt`
- #31 scene 6 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0031-glm-5.3-free-scene-6.txt`
- #33 scene 6 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0033-glm-5.3-free-scene-6.txt`
- #39 scene 9 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0039-glm-5.3-free-scene-9.txt`
- #44 scene 11 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0044-intellect-4-free-scene-11.txt`
- #51 scene 6 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | scene 6 rewrite: Error: unknown thing "log". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money_bag chest kite dhol ball bag umbrell | `requests/0051-nemotron-3.5-super-vl-120b-a12b-scene-6-rewrite.txt`
- #54 scene 9 rewrite | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0054-intellect-4-free-scene-9-rewrite.txt`
- #55 scene 9 rewrite | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0055-intellect-4-free-scene-9-rewrite.txt`
- #59 scene 3 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 3 rewrite: Error: unknown fx "crystal". Use one of: wiring rain snow fireflies leaves bubbles confetti smoke fire sparkle burst ripples speed ray arrow mark tag say think zoom split bars count timeline ring cross zzz notes hearts dim stone crust crystals evaporate splash lightning wind dust su | `requests/0059-nemotron-3.5-super-vl-120b-a12b-scene-3-rewrite.txt`

## Warnings
```
none
```

## End of the log
```
04:35:46 #57 accepted | scene 11 rewrite
04:35:46 [parallel] accepted: 10 | 919 characters
04:35:46 [review] asking qwen/qwen3.8-27b
04:35:46 #64 sent | picture review | groq | groq key | qwen/qwen3.8-27b
04:35:46 #64 ended | HTTP 200 | 0.7 s | 292 reply characters | finish: stop
04:35:46 #64 accepted | picture review: {"score": 8, "fixes": ["Make the water surface visibly liquid (waves) next to the ice to emphasize it is not frozen.", "Add a small crack or open water gap in the ice floe to show it is not a solid sheet.", "Ensure the Hindi text bubble is fully visible and not cut off in the final f
04:37:07 #63 ended | HTTP 200 | 89.3 s | 948 reply characters | finish: stop
04:37:07 #63 accepted | scene 3 rewrite
04:37:07 [parallel] accepted: 2 | 948 characters
04:37:07 [review] asking qwen/qwen3.8-27b
04:37:07 #65 sent | picture review | groq | groq key | qwen/qwen3.8-27b
04:37:08 #65 ended | HTTP 200 | 0.8 s | 403 reply characters | finish: stop
04:37:08 #65 accepted | picture review: {"score": 9, "fixes": ["Make the ice crystals in the final frame more distinct and less like a generic white blob.", "Add a subtle 'freezing' transition effect (e.g., blue tint) in the middle frame to show the change.", "Ensure the 'बिगान' label is clearly readable against the white 
04:37:41 #61 ended | HTTP 200 | 195.6 s | 773 reply characters | finish: stop
04:37:41 #61 accepted | scene 6 rewrite
04:37:41 [parallel] accepted: 5 | 773 characters
04:37:41 [parallel] scene 2 score 4.0 | Make the liquid level visibly drop in the final frame to show shrinking.; Add a clear visual cue for increased density, such as particles packing tighter.; Ensure the 'density' label is clearly associ
04:37:41 [parallel] scene 1 score 5.0 | Add a second, distinct solid object (e.g., a rock) sinking to the bottom in the first frame.; Ensure the sinking object is clearly visible and separate from the ice in the start frame.; Make the ice f
04:37:41 [parallel] scene 9 score 7.0 | Add visible ice crystals at the top to contrast with the liquid water below.; Make the water surface line more distinct to clearly separate the solid and liquid zones.; Increase the size of the 'तरल' 
04:37:41 [parallel] scene 11 score 8.0 | Make the water surface visibly liquid (waves) next to the ice to emphasize it is not frozen.; Add a small crack or open water gap in the ice floe to show it is not a solid sheet.; Ensure the Hindi tex
04:37:41 [parallel] scene 3 score 9.0 | Make the ice crystals in the final frame more distinct and less like a generic white blob.; Add a subtle 'freezing' transition effect (e.g., blue tint) in the middle frame to show the change.; Ensure 
04:37:45 [review] asking qwen/qwen3.8-27b
04:37:45 #66 sent | picture review | groq | groq key | qwen/qwen3.8-27b
04:37:46 #66 ended | HTTP 200 | 0.9 s | 313 reply characters | finish: stop
04:37:46 #66 accepted | picture review: {"score": 2, "fixes": ["Replace the large grey rock with a small wooden log floating on the water.", "Add a stone sinking below the water surface to show it going down.", "Remove the speech bubbles to let the visual action tell the story.", "Ensure the boat stays on the surface while
04:37:46 [parallel] scene 6 score 2.0 | Replace the large grey rock with a small wooden log floating on the water.; Add a stone sinking below the water surface to show it going down.; Remove the speech bubbles to let the visual action tell 
04:37:46 [library] library used in 11 of 11 scenes as written | places 11, people 1, animals 6, objects 18, effects 7
04:37:46 [parallel] ready: बर्फ क्यों तैरती है? | 19 min
04:37:46 [quality] scene 1 score 5.0
04:37:46 [quality] scene 2 score 4.0
04:37:46 [quality] scene 3 score 9.0
04:37:47 [quality] scene 4 score 8.0
04:37:47 [quality] scene 5 score 7.0
04:37:47 [quality] scene 6 score 3.0
04:37:47 [quality] scene 7 score 5.0
04:37:47 [quality] scene 8 score 7.0
04:37:47 [quality] scene 9 score 7.0
04:37:47 [quality] scene 10 score 7.0
04:37:47 [quality] scene 11 score 8.0
04:37:47 [quality] review passed | 11 of 11 scenes seen
```
