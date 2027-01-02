# Code reel debug
Run 24, attempt 1, commit 6811c6d9
74 requests, 29 with a problem

## By model
- groq qwen/qwen3.8-27b: 18 requests (18 accepted), average 1 s
- nvidia GET models: 1 requests (1 replied), average 0 s
- nvidia deepseek-ai/deepseek-v4.1-flash: 1 requests (1 HTTP 410), average 0 s
- nvidia minimaxai/minimax-m3.1-flash: 1 requests (1 failed), average 90 s
- nvidia moonshotai/kimi-k3.1-pro: 1 requests (1 failed), average 90 s
- nvidia nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 requests (1 replied), average 0 s
- nvidia nvidia/nemotron-3-ultra-550b-a55b: 1 requests (1 HTTP 404), average 0 s
- nvidia nvidia/nemotron-3.5-bolt-e4b: 1 requests (1 failed), average 90 s
- nvidia nvidia/nemotron-3.5-lightning-30b-a3b: 1 requests (1 replied), average 0 s
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b: 31 requests (1 HTTP 503, 16 accepted, 13 rejected, 1 replied), average 123 s
- nvidia poolside/laguna-xs-2.1: 1 requests (1 replied), average 0 s
- nvidia qwen/qwen3.5-397b-a17b: 1 requests (1 HTTP 410), average 0 s
- nvidia qwen/qwen4-35b-a3b: 1 requests (1 replied), average 1 s
- nvidia stepfun-ai/step-5-preview: 1 requests (1 failed), average 90 s
- nvidia thinkingmachines/inkling-2-mini: 3 requests (2 accepted, 1 replied), average 41 s
- nvidia thinkingmachines/inkling-2-small: 1 requests (1 failed), average 90 s
- nvidia z-ai/glm-5.3-flash: 1 requests (1 failed), average 90 s
- openrouter nvidia/nemotron-3-ultra-550b-a55b:free: 1 requests (1 HTTP 404), average 1 s
- openrouter prime-intellect/intellect-4:free: 4 requests (2 HTTP 429, 2 accepted), average 31 s
- openrouter z-ai/glm-5.3:free: 3 requests (3 HTTP 429), average 1 s

## By step, in order of the requests
- **model list**: #1 GET models key 1: replied
- **start check**: #2 glm-5.3-flash key 1: failed → #3 nemotron-3.5-super-vl-120b-a12b key 1: replied → #4 inkling-2-mini key 1: replied → #5 inkling-2-small key 1: failed → #6 nemotron-3-ultra-550b-a55b key 1: HTTP 404 → #7 step-5-preview key 1: failed → #8 qwen4-35b-a3b key 1: replied → #9 minimax-m3.1-flash key 1: failed → #10 nemotron-3.5-bolt-e4b key 1: failed → #11 nemotron-3-nano-omni-30b-a3b-reasoning key 1: replied → #12 nemotron-3.5-lightning-30b-a3b key 1: replied → #13 deepseek-v4.1-flash key 1: HTTP 410 → #14 nemotron-3.5-super-vl-120b-a12b key 1: HTTP 503 → #15 kimi-k3.1-pro key 1: failed → #16 qwen3.5-397b-a17b key 1: HTTP 410 → #17 laguna-xs-2.1 key 1: replied
- **script**: #18 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **script critic**: #19 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **storyboard**: #20 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **kit**: #21 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **picture review**: #22 qwen3.8-27b groq key: accepted → #34 qwen3.8-27b groq key: accepted → #36 qwen3.8-27b groq key: accepted → #40 qwen3.8-27b groq key: accepted → #44 qwen3.8-27b groq key: accepted → #46 qwen3.8-27b groq key: accepted → #50 qwen3.8-27b groq key: accepted → #51 qwen3.8-27b groq key: accepted → #53 qwen3.8-27b groq key: accepted → #54 qwen3.8-27b groq key: accepted → #56 qwen3.8-27b groq key: accepted → #61 qwen3.8-27b groq key: accepted → #65 qwen3.8-27b groq key: accepted → #66 qwen3.8-27b groq key: accepted → #67 qwen3.8-27b groq key: accepted → #69 qwen3.8-27b groq key: accepted → #73 qwen3.8-27b groq key: accepted → #74 qwen3.8-27b groq key: accepted
- **scene 1**: #23 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #39 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 2**: #24 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #41 intellect-4:free openrouter key: accepted
- **scene 3**: #25 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #43 intellect-4:free openrouter key: HTTP 429 → #45 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 4**: #26 nemotron-3-ultra-550b-a55b:free openrouter key: HTTP 404 → #27 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #42 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #55 inkling-2-mini key 1: accepted
- **scene 5**: #28 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 6**: #29 glm-5.3:free openrouter key: HTTP 429 → #30 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 7**: #31 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #47 intellect-4:free openrouter key: HTTP 429 → #48 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 8**: #32 glm-5.3:free openrouter key: HTTP 429 → #33 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #49 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 9**: #35 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 10**: #37 glm-5.3:free openrouter key: HTTP 429 → #38 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #52 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 8 rewrite**: #57 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #64 nemotron-3.5-super-vl-120b-a12b key 3: accepted → #70 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #71 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #72 inkling-2-mini key 1: accepted
- **scene 1 rewrite**: #58 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #63 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 6 rewrite**: #59 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 9 rewrite**: #60 intellect-4:free openrouter key: accepted
- **scene 3 rewrite**: #62 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #68 nemotron-3.5-super-vl-120b-a12b key 1: accepted

## Every problem
- #2 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0002-glm-5.3-flash-start-check.txt`
- #5 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0005-inkling-2-small-start-check.txt`
- #6 start check | nvidia/nemotron-3-ultra-550b-a55b key 1 | HTTP 404 | {"status":404,"title":"Not Found","detail":"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'"} | `requests/0006-nemotron-3-ultra-550b-a55b-start-check.txt`
- #7 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0007-step-5-preview-start-check.txt`
- #9 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0009-minimax-m3.1-flash-start-check.txt`
- #10 start check | nvidia/nemotron-3.5-bolt-e4b key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0010-nemotron-3.5-bolt-e4b-start-check.txt`
- #13 start check | deepseek-ai/deepseek-v4.1-flash key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} | `requests/0013-deepseek-v4.1-flash-start-check.txt`
- #14 start check | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0014-nemotron-3.5-super-vl-120b-a12b-start-check.txt`
- #15 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0015-kimi-k3.1-pro-start-check.txt`
- #16 start check | qwen/qwen3.5-397b-a17b key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} | `requests/0016-qwen3.5-397b-a17b-start-check.txt`
- #23 scene 1 | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | scene 1: SyntaxError: Identifier 'x' has already been declared | `requests/0023-nemotron-3.5-super-vl-120b-a12b-scene-1.txt`
- #24 scene 2 | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 2: too static: several large parts must move, turn, grow or appear over time using t and p | `requests/0024-nemotron-3.5-super-vl-120b-a12b-scene-2.txt`
- #25 scene 3 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 3: SyntaxError: Unexpected token ')' | `requests/0025-nemotron-3.5-super-vl-120b-a12b-scene-3.txt`
- #26 scene 4 | nvidia/nemotron-3-ultra-550b-a55b:free openrouter key | HTTP 404 | {"error":{"message":"Provider returned error","code":404,"metadata":{"raw":"{\"status\":404,\"title\":\"Not Found\",\"detail\":\"Function '8c5526a6-7ce6-4d65-b5d6-62c72144cf15': Not found for account '[LONG_TOKEN]'\"}","provider_name":"Nvidia","is_byok":false}},"user_i | `requests/0026-nemotron-3-ultra-550b-a55b-free-scene-4.txt`
- #27 scene 4 | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | scene 4: Error: unknown fx "steam". Use one of: wiring rain snow fireflies leaves bubbles confetti smoke fire sparkle burst ripples speed ray arrow mark tag say think zoom split bars count timeline ring cross zzz notes hearts dim stone crust crystals evaporate splash lightning wind dust sunrays flow | `requests/0027-nemotron-3.5-super-vl-120b-a12b-scene-4.txt`
- #29 scene 6 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0029-glm-5.3-free-scene-6.txt`
- #31 scene 7 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 7: Error: unknown thing "kernel". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money_bag chest kite dhol ball bag umbrella lad | `requests/0031-nemotron-3.5-super-vl-120b-a12b-scene-7.txt`
- #32 scene 8 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0032-glm-5.3-free-scene-8.txt`
- #33 scene 8 | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 8: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself | `requests/0033-nemotron-3.5-super-vl-120b-a12b-scene-8.txt`
- #37 scene 10 | z-ai/glm-5.3:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"z-ai/glm-5.3:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"Decart","is_byok":false,"prov | `requests/0037-glm-5.3-free-scene-10.txt`
- #38 scene 10 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 10: SyntaxError: Unexpected token ')' | `requests/0038-nemotron-3.5-super-vl-120b-a12b-scene-10.txt`
- #42 scene 4 | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 4: Error: unknown option "background" in A.fx, it would be ignored. Use a documented option or draw that part yourself | `requests/0042-nemotron-3.5-super-vl-120b-a12b-scene-4.txt`
- #43 scene 3 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0043-intellect-4-free-scene-3.txt`
- #47 scene 7 | prime-intellect/intellect-4:free openrouter key | HTTP 429 | {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"prime-intellect/intellect-4:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok","provider_name":"PrimeIntellect | `requests/0047-intellect-4-free-scene-7.txt`
- #57 scene 8 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | scene 8 rewrite: Error: unknown thing "coconut". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money_bag chest kite dhol ball bag umb | `requests/0057-nemotron-3.5-super-vl-120b-a12b-scene-8-rewrite.txt`
- #58 scene 1 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 1 rewrite: too static: several large parts must move, turn, grow or appear over time using t and p | `requests/0058-nemotron-3.5-super-vl-120b-a12b-scene-1-rewrite.txt`
- #62 scene 3 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 3 rewrite: too static: several large parts must move, turn, grow or appear over time using t and p | `requests/0062-nemotron-3.5-super-vl-120b-a12b-scene-3-rewrite.txt`
- #70 scene 8 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | scene 8 rewrite: Error: unknown thing "coconut". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money_bag chest kite dhol ball bag umb | `requests/0070-nemotron-3.5-super-vl-120b-a12b-scene-8-rewrite.txt`
- #71 scene 8 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | scene 8 rewrite: TypeError: T.step is not a function | `requests/0071-nemotron-3.5-super-vl-120b-a12b-scene-8-rewrite.txt`

## Warnings
```
none
```

## End of the log
```
23:12:48 [parallel] 7 | nvidia/nemotron-3.5-super-vl-120b-a12b
23:12:48 #70 sent | scene 8 rewrite | nvidia | key 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
23:15:40 #70 ended | HTTP 200 | 171.7 s | 690 reply characters | finish: stop
23:15:40 #70 REJECTED | scene 8 rewrite: Error: unknown thing "coconut". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money_bag chest kite dhol ball bag umb
23:15:40 [parallel] rejected: 7 | Error: unknown thing "coconut". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money
23:15:40 [parallel] 7 | nvidia/nemotron-3.5-super-vl-120b-a12b
23:15:40 #71 sent | scene 8 rewrite | nvidia | key 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
23:18:05 #71 ended | HTTP 200 | 145.4 s | 851 reply characters | finish: stop
23:18:05 #71 REJECTED | scene 8 rewrite: TypeError: T.step is not a function
23:18:05 [parallel] rejected: 7 | TypeError: T.step is not a function
23:18:05 [nvidia] 1 piece(s) still missing: trying the next model
23:18:05 [parallel] 7 | thinkingmachines/inkling-2-mini
23:18:05 #72 sent | scene 8 rewrite | nvidia | key 1 | thinkingmachines/inkling-2-mini
23:19:02 #72 ended | HTTP 200 | 56.5 s | 1048 reply characters | finish: stop
23:19:02 #72 accepted | scene 8 rewrite
23:19:02 [parallel] accepted: 7 | 1048 characters
23:19:02 [review] asking qwen/qwen3.8-27b
23:19:02 #73 sent | picture review | groq | groq key | qwen/qwen3.8-27b
23:19:02 #73 ended | HTTP 200 | 0.6 s | 313 reply characters | finish: stop
23:19:02 #73 accepted | picture review: {"score": 2, "fixes": ["Replace the boy and room with a close-up of a food item (e.g., egg white).", "Highlight the specific soft white part mentioned in the narration.", "Remove the irrelevant blue backpack and bookshelf from the scene.", "Ensure the visual subject matches the text 
23:19:02 [parallel] scene 8 score 2.0 | Replace the boy and room with a close-up of a food item (e.g., egg white).; Highlight the specific soft white part mentioned in the narration.; Remove the irrelevant blue backpack and bookshelf from t
23:19:41 [review] asking qwen/qwen3.8-27b
23:19:41 #74 sent | picture review | groq | groq key | qwen/qwen3.8-27b
23:19:41 #74 ended | HTTP 200 | 0.5 s | 335 reply characters | finish: stop
23:19:41 #74 accepted | picture review: {"score": 2, "fixes": ["Replace the boy and backpack with a close-up of a white food item (e.g., mutton bone marrow).", "Add a hand holding a spoon or knife to indicate the eating action.", "Remove the unrelated room background to focus on the food.", "Ensure the white part is clearl
23:19:41 [parallel] scene 8 score 2.0 | Replace the boy and backpack with a close-up of a white food item (e.g., mutton bone marrow).; Add a hand holding a spoon or knife to indicate the eating action.; Remove the unrelated room background 
23:19:41 [parallel] scene 8: plain scene
23:19:41 [library] library used in 10 of 10 scenes as written | places 10, people 3, animals 0, objects 9, effects 5
23:19:41 [parallel] ready: पॉपकॉर्न फटने का असली Reason | 36 min
23:19:42 [quality] scene 1 score 3.0
23:19:42 [quality] scene 2 score 8.0
23:19:42 [quality] scene 3 score 4.0
23:19:42 [quality] scene 4 score 8.0
23:19:42 [quality] scene 5 score 7.0
23:19:42 [quality] scene 6 score 7.0
23:19:42 [quality] scene 7 score 7.0
23:19:42 [quality] scene 8 score 2.0
23:19:42 [quality] scene 9 score 8.0
23:19:42 [quality] scene 10 score 8.0
23:19:42 [quality] review passed | 10 of 10 scenes seen
```
