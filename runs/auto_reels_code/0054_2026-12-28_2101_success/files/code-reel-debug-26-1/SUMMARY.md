# Code reel debug
Run 26, attempt 1, commit 515e9a1b
59 requests, 25 with a problem

## By model
- groq qwen/qwen3.8-27b: 12 requests (12 accepted), 0 empty or cut off, average 1 s
- nvidia GET models: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia deepseek-ai/deepseek-v4.1-flash: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia minimaxai/minimax-m3.1-flash: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia moonshotai/kimi-k3.1-pro: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3-ultra-550b-a55b: 1 requests (1 HTTP 404), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-bolt-e4b: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3.5-lightning-30b-a3b: 1 requests (1 replied), 0 empty or cut off, average 1 s
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b: 21 requests (1 HTTP 503, 15 accepted, 4 rejected, 1 replied), 0 empty or cut off, average 127 s
- nvidia poolside/laguna-xs-2.1: 1 requests (1 replied), 0 empty or cut off, average 16 s
- nvidia qwen/qwen3.5-397b-a17b: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia qwen/qwen4-35b-a3b: 1 requests (1 replied), 0 empty or cut off, average 14 s
- nvidia stepfun-ai/step-5-preview: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia thinkingmachines/inkling-2-mini: 2 requests (1 HTTP 503, 1 replied), 0 empty or cut off, average 1 s
- nvidia thinkingmachines/inkling-2-small: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia z-ai/glm-5.3-flash: 2 requests (2 failed), 0 empty or cut off, average 90 s
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free: 1 requests (1 HTTP 404), 0 empty or cut off, average 0 s
- openrouter particle-ai/particle-1:free: 1 requests (1 HTTP 429), 0 empty or cut off, average 0 s
- openrouter prime-intellect/intellect-4:free: 3 requests (3 HTTP 429), 0 empty or cut off, average 0 s
- openrouter z-ai/glm-5.3:free: 3 requests (3 HTTP 429), 0 empty or cut off, average 1 s

## Top failure reasons by model
- nvidia deepseek-ai/deepseek-v4.1-flash
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} (#17)
- nvidia minimaxai/minimax-m3.1-flash
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#16)
- nvidia moonshotai/kimi-k3.1-pro
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#5)
- nvidia nvidia/nemotron-3-ultra-550b-a55b
  - 1× HTTP 404: {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} (#11)
- nvidia nvidia/nemotron-3.5-bolt-e4b
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#10)
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b
  - 2× rejected: SyntaxError: Unexpected token ')' (#26, #31)
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#13)
  - 1× rejected: scene 2: "thing:chalkboard" is not in the library or in custom (#23)
  - 1× rejected: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself (#33)
- nvidia qwen/qwen3.5-397b-a17b
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} (#18)
- nvidia stepfun-ai/step-5-preview
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#6)
- nvidia thinkingmachines/inkling-2-mini
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#20)
- nvidia thinkingmachines/inkling-2-small
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#4, #15)
- nvidia z-ai/glm-5.3-flash
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#2, #19)
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free
  - 1× HTTP 404: {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account 'sxpm0VR-k (#28)
- openrouter particle-ai/particle-1:free
  - 1× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"particle-ai/particle-1:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own l (#50)
- openrouter prime-intellect/intellect-4:free
  - 3× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your  (#43, #44, #47)
- openrouter z-ai/glm-5.3:free
  - 3× HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: htt (#32, #36, #39)

## By step, in order of the requests
- **model list**: #1 GET models key 1: replied
- **start check**: #2 glm-5.3-flash key 1: failed → #3 nemotron-3.5-super-vl-120b-a12b key 1: replied → #4 inkling-2-small key 1: failed → #5 kimi-k3.1-pro key 1: failed → #6 step-5-preview key 1: failed → #7 qwen4-35b-a3b key 1: replied → #8 nemotron-3.5-lightning-30b-a3b key 1: replied → #9 inkling-2-mini key 1: replied → #10 nemotron-3.5-bolt-e4b key 1: failed → #11 nemotron-3-ultra-550b-a55b key 1: HTTP 404 → #12 laguna-xs-2.1 key 1: replied → #13 nemotron-3.5-super-vl-120b-a12b key 1: HTTP 503 → #14 nemotron-3-nano-omni-30b-a3b-reasoning key 1: replied → #15 inkling-2-small key 1: failed → #16 minimax-m3.1-flash key 1: failed → #17 deepseek-v4.1-flash key 1: HTTP 410 → #18 qwen3.5-397b-a17b key 1: HTTP 410 → #19 glm-5.3-flash key 1: failed → #20 inkling-2-mini key 1: HTTP 503
- **script**: #21 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **script critic**: #22 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **storyboard**: #23 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #24 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 1**: #25 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 3**: #26 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #43 intellect-4:free openrouter key: HTTP 429 → #44 intellect-4:free openrouter key: HTTP 429 → #45 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 2**: #27 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 4**: #28 nemotron-3-ultra-550b-a55b:free openrouter key: HTTP 404 → #30 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **picture review**: #29 qwen3.8-27b groq key: accepted → #34 qwen3.8-27b groq key: accepted → #37 qwen3.8-27b groq key: accepted → #42 qwen3.8-27b groq key: accepted → #46 qwen3.8-27b groq key: accepted → #49 qwen3.8-27b groq key: accepted → #52 qwen3.8-27b groq key: accepted → #53 qwen3.8-27b groq key: accepted → #54 qwen3.8-27b groq key: accepted → #55 qwen3.8-27b groq key: accepted → #57 qwen3.8-27b groq key: accepted → #59 qwen3.8-27b groq key: accepted
- **scene 5**: #31 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #47 intellect-4:free openrouter key: HTTP 429 → #48 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 6**: #32 glm-5.3:free openrouter key: HTTP 429 → #33 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #50 particle-1:free openrouter key: HTTP 429 → #51 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 7**: #35 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 8**: #36 glm-5.3:free openrouter key: HTTP 429 → #38 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 9**: #39 glm-5.3:free openrouter key: HTTP 429 → #40 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 10**: #41 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 2 rewrite**: #56 nemotron-3.5-super-vl-120b-a12b key 1: accepted → #58 nemotron-3.5-super-vl-120b-a12b key 1: accepted

## Every problem
- #2 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0002-glm-5.3-flash-start-check.txt`
- #4 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0004-inkling-2-small-start-check.txt`
- #5 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0005-kimi-k3.1-pro-start-check.txt`
- #6 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0006-step-5-preview-start-check.txt`
- #10 start check | nvidia/nemotron-3.5-bolt-e4b key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0010-nemotron-3.5-bolt-e4b-start-check.txt`
- #11 start check | nvidia/nemotron-3-ultra-550b-a55b key 1 | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0011-nemotron-3-ultra-550b-a55b-start-check.txt`
- #13 start check | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0013-nemotron-3.5-super-vl-120b-a12b-start-check.txt`
- #15 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0015-inkling-2-small-start-check.txt`
- #16 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0016-minimax-m3.1-flash-start-check.txt`
- #17 start check | deepseek-ai/deepseek-v4.1-flash key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} | `requests/0017-deepseek-v4.1-flash-start-check.txt`
- #18 start check | qwen/qwen3.5-397b-a17b key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} | `requests/0018-qwen3.5-397b-a17b-start-check.txt`
- #19 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0019-glm-5.3-flash-start-check.txt`
- #20 start check | thinkingmachines/inkling-2-mini key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0020-inkling-2-mini-start-check.txt`
- #23 storyboard | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | storyboard: scene 2: "thing:chalkboard" is not in the library or in custom | `requests/0023-nemotron-3.5-super-vl-120b-a12b-storyboard.txt`
- #26 scene 3 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 3: SyntaxError: Unexpected token ')' | `requests/0026-nemotron-3.5-super-vl-120b-a12b-scene-3.txt`
- #28 scene 4 | nvidia/nemotron-3-ultra-550b-a55b:free openrouter key | HTTP 404 | {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'\"}","provider_name":"Nvidia","is_byok":false}},"user_i | `requests/0028-nemotron-3-ultra-550b-a55b-free-scene-4.txt`
- #31 scene 5 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 5: SyntaxError: Unexpected token ')' | `requests/0031-nemotron-3.5-super-vl-120b-a12b-scene-5.txt`
- #32 scene 6 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0032-glm-5.3-free-scene-6.txt`
- #33 scene 6 | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 6: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself | `requests/0033-nemotron-3.5-super-vl-120b-a12b-scene-6.txt`
- #36 scene 8 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0036-glm-5.3-free-scene-8.txt`
- #39 scene 9 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0039-glm-5.3-free-scene-9.txt`
- #43 scene 3 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0043-intellect-4-free-scene-3.txt`
- #44 scene 3 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0044-intellect-4-free-scene-3.txt`
- #47 scene 5 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0047-intellect-4-free-scene-5.txt`
- #50 scene 6 | particle-ai/particle-1:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"particle-ai/particle-1:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Particle AI","is_by | `requests/0050-particle-1-free-scene-6.txt`

## Warnings
```
none
```

## End of the log
```
15:52:08 #55 ended | HTTP 200 | 0.7 s | 308 reply characters | finish: stop
15:52:08 #55 accepted | picture review: {"score": 8, "fixes": ["Make the wormhole in the thought bubble larger and more distinct", "Add a small 'no' symbol or question mark near the wormhole to emphasize 'not seen'", "Ensure the calculator is fully visible in all frames", "Add subtle motion lines to the scientist's pointin
15:52:08 [parallel] scene 6 score 8.0 | Make the wormhole in the thought bubble larger and more distinct; Add a small 'no' symbol or question mark near the wormhole to emphasize 'not seen'; Ensure the calculator is fully visible in all fram
15:52:08 [parallel] scene 7 score 8.0 | Make the star shape more distinct from the sun in the final frame; Add a clear opening action (e.g., sun splitting) to show 'opening'; Increase size difference between start and end frames for stronge
15:52:08 [parallel] scene 8 score 8.0 | Make the Hindi text 'एक्सोटिक मैटर नहीं है' sharper and less blurry.; Ensure the colored spheres inside the flask remain clearly visible and distinct in all frames.; Keep the flask and spheres fully w
15:52:08 [parallel] scene 9 score 9.0 | Add a motion trail or speed lines behind the rocket to visually emphasize 'instant' travel.; Increase the distance the rocket travels between the first and second frames to show actual movement.; Ensu
15:52:08 [parallel] scene 10 score 8.0 | Remove the 'समीकरण' text overlay on the character's chest in the final frame.; Ensure the dotted line connecting the hand to the star does not overlap the character's face.
15:52:08 [parallel] 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
15:52:08 #56 sent | scene 2 rewrite | nvidia | key 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
15:55:45 #56 ended | HTTP 200 | 217.6 s | 635 reply characters | finish: stop
15:55:45 #56 accepted | scene 2 rewrite
15:55:45 [parallel] accepted: 1 | 635 characters
15:55:45 [review] asking qwen/qwen3.8-27b
15:55:45 #57 sent | picture review | groq | groq key | qwen/qwen3.8-27b
15:55:46 #57 ended | HTTP 200 | 0.9 s | 298 reply characters | finish: stop
15:55:46 #57 accepted | picture review: {"score": 4, "fixes": ["Replace atom with a curved grid or warped fabric to show bent space", "Add a light beam bending around a mass to illustrate gravity", "Remove atom model which contradicts the space-bending concept", "Show a straight line curving on a warped surface instead of 
15:55:46 [parallel] scene 2 score 4.0 | Replace atom with a curved grid or warped fabric to show bent space; Add a light beam bending around a mass to illustrate gravity; Remove atom model which contradicts the space-bending concept; Show a
15:55:46 [parallel] 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
15:55:46 #58 sent | scene 2 rewrite | nvidia | key 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
15:57:56 #58 ended | HTTP 200 | 129.6 s | 740 reply characters | finish: stop
15:57:56 #58 accepted | scene 2 rewrite
15:57:56 [parallel] accepted: 1 | 740 characters
15:57:56 [review] asking qwen/qwen3.8-27b
15:57:56 #59 sent | picture review | groq | groq key | qwen/qwen3.8-27b
15:57:57 #59 ended | HTTP 200 | 0.8 s | 268 reply characters | finish: stop
15:57:57 #59 accepted | picture review: {"score": 4, "fixes": ["Add a visual of a curved grid or warped fabric to represent bent space.", "Draw a mass (like a star) causing the grid to curve.", "Show light rays bending around the curved space.", "Remove the flat grid lines that do not show any curvature."]}
15:57:57 [parallel] scene 2 score 4.0 | Add a visual of a curved grid or warped fabric to represent bent space.; Draw a mass (like a star) causing the grid to curve.; Show light rays bending around the curved space.; Remove the flat grid li
15:57:57 [library] library used in 10 of 10 scenes as written | places 10, people 3, animals 0, objects 20, effects 6
15:57:57 [parallel] ready: तारे तक पहुंचने का शॉर्टकट | 24 min
15:57:57 [quality] scene 1 score 7.0
15:57:57 [quality] scene 2 score 4.0
15:57:57 [quality] scene 3 score 7.0
15:57:57 [quality] scene 4 score 8.0
15:57:57 [quality] scene 5 score 7.0
15:57:57 [quality] scene 6 score 8.0
15:57:57 [quality] scene 7 score 8.0
15:57:57 [quality] scene 8 score 8.0
15:57:58 [quality] scene 9 score 9.0
15:57:58 [quality] scene 10 score 8.0
15:57:58 [quality] review passed | 10 of 10 scenes seen
```
