# Code reel debug
Run 46, attempt 1, commit d8d6644a
65 requests, 23 with a problem

## By model
- groq qwen/qwen3.8-27b: 15 requests (15 accepted), 0 empty or cut off, average 0 s
- nvidia GET models: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia deepseek-ai/deepseek-v4.1-flash: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia minimaxai/minimax-m3.1-flash: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia moonshotai/kimi-k3.1-pro: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-bolt-e4b: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3.5-lightning-30b-a3b: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b: 26 requests (1 HTTP 503, 16 accepted, 8 rejected, 1 replied), 0 empty or cut off, average 62 s
- nvidia poolside/laguna-xs-2.1: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia qwen/qwen3.5-397b-a17b: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia qwen/qwen4-35b-a3b: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia stepfun-ai/step-5-preview: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia thinkingmachines/inkling-2-mini: 2 requests (1 HTTP 503, 1 replied), 0 empty or cut off, average 0 s
- nvidia thinkingmachines/inkling-2-small: 3 requests (1 HTTP 503, 1 accepted, 1 replied), 0 empty or cut off, average 12 s
- nvidia z-ai/glm-5.3-flash: 5 requests (1 HTTP 503, 1 accepted, 1 failed, 1 rejected, 1 replied), 0 empty or cut off, average 212 s

## Top failure reasons by model
- nvidia deepseek-ai/deepseek-v4.1-flash
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} (#11)
- nvidia minimaxai/minimax-m3.1-flash
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#5, #22)
- nvidia moonshotai/kimi-k3.1-pro
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#10, #20)
- nvidia nvidia/nemotron-3.5-bolt-e4b
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#12)
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b
  - 2× rejected: SyntaxError: Unexpected token ')' (#52, #57)
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#13)
  - 1× rejected: scene 4: bg must be one of: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave mandir mandap mela cricket_g (#25)
  - 1× rejected: Error: unknown time "evening". Use one of: dawn day dusk night monsoon sepia (#28)
  - 1× rejected: Error: unknown time "morning". Use one of: dawn day dusk night monsoon sepia (#30)
- nvidia qwen/qwen3.5-397b-a17b
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} (#18)
- nvidia stepfun-ai/step-5-preview
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#4, #21)
- nvidia thinkingmachines/inkling-2-mini
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#19)
- nvidia thinkingmachines/inkling-2-small
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#17)
- nvidia z-ai/glm-5.3-flash
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#14)
  - 1× rejected: Error: unknown time "morning". Use one of: dawn day dusk night monsoon sepia (#45)
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=300) (#60)

## By step, in order of the requests
- **model list**: #1 GET models key 1: replied
- **start check**: #2 nemotron-3.5-super-vl-120b-a12b key 1: replied → #3 glm-5.3-flash key 1: replied → #4 step-5-preview key 1: failed → #5 minimax-m3.1-flash key 1: failed → #6 inkling-2-small key 1: replied → #7 qwen4-35b-a3b key 1: replied → #8 nemotron-3.5-lightning-30b-a3b key 1: replied → #9 inkling-2-mini key 1: replied → #10 kimi-k3.1-pro key 1: failed → #11 deepseek-v4.1-flash key 1: HTTP 410 → #12 nemotron-3.5-bolt-e4b key 1: failed → #13 nemotron-3.5-super-vl-120b-a12b key 1: HTTP 503 → #14 glm-5.3-flash key 1: HTTP 503 → #15 nemotron-3-nano-omni-30b-a3b-reasoning key 1: replied → #16 laguna-xs-2.1 key 1: replied → #17 inkling-2-small key 1: HTTP 503 → #18 qwen3.5-397b-a17b key 1: HTTP 410 → #19 inkling-2-mini key 1: HTTP 503 → #20 kimi-k3.1-pro key 1: failed → #21 step-5-preview key 1: failed → #22 minimax-m3.1-flash key 1: failed
- **script**: #23 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **script critic**: #24 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **storyboard**: #25 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #26 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 1**: #27 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 2**: #28 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #39 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 3**: #29 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 4**: #30 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #41 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #45 glm-5.3-flash key 1: rejected → #48 glm-5.3-flash key 1: accepted
- **picture review**: #31 qwen3.8-27b groq key: accepted → #34 qwen3.8-27b groq key: accepted → #37 qwen3.8-27b groq key: accepted → #40 qwen3.8-27b groq key: accepted → #42 qwen3.8-27b groq key: accepted → #44 qwen3.8-27b groq key: accepted → #46 qwen3.8-27b groq key: accepted → #47 qwen3.8-27b groq key: accepted → #49 qwen3.8-27b groq key: accepted → #54 qwen3.8-27b groq key: accepted → #58 qwen3.8-27b groq key: accepted → #59 qwen3.8-27b groq key: accepted → #61 qwen3.8-27b groq key: accepted → #63 qwen3.8-27b groq key: accepted → #65 qwen3.8-27b groq key: accepted
- **scene 5**: #32 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 6**: #33 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 7**: #35 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #43 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 8**: #36 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 9**: #38 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 8 rewrite**: #50 nemotron-3.5-super-vl-120b-a12b key 1: accepted → #64 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 3 rewrite**: #51 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #56 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 7 rewrite**: #52 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #57 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #60 glm-5.3-flash key 1: failed → #62 inkling-2-small key 2: accepted
- **scene 1 rewrite**: #53 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 5 rewrite**: #55 nemotron-3.5-super-vl-120b-a12b key 2: accepted

## Every problem
- #4 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0004-step-5-preview-start-check.txt`
- #5 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0005-minimax-m3.1-flash-start-check.txt`
- #10 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0010-kimi-k3.1-pro-start-check.txt`
- #11 start check | deepseek-ai/deepseek-v4.1-flash key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} | `requests/0011-deepseek-v4.1-flash-start-check.txt`
- #12 start check | nvidia/nemotron-3.5-bolt-e4b key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0012-nemotron-3.5-bolt-e4b-start-check.txt`
- #13 start check | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0013-nemotron-3.5-super-vl-120b-a12b-start-check.txt`
- #14 start check | z-ai/glm-5.3-flash key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0014-glm-5.3-flash-start-check.txt`
- #17 start check | thinkingmachines/inkling-2-small key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0017-inkling-2-small-start-check.txt`
- #18 start check | qwen/qwen3.5-397b-a17b key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} | `requests/0018-qwen3.5-397b-a17b-start-check.txt`
- #19 start check | thinkingmachines/inkling-2-mini key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0019-inkling-2-mini-start-check.txt`
- #20 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0020-kimi-k3.1-pro-start-check.txt`
- #21 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0021-step-5-preview-start-check.txt`
- #22 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0022-minimax-m3.1-flash-start-check.txt`
- #25 storyboard | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | storyboard: scene 4: bg must be one of: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave mandir mandap mela cricket_ground courtroom bank police_station library_room gameshow panchayat train_coac | `requests/0025-nemotron-3.5-super-vl-120b-a12b-storyboard.txt`
- #28 scene 2 | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 2: Error: unknown time "evening". Use one of: dawn day dusk night monsoon sepia | `requests/0028-nemotron-3.5-super-vl-120b-a12b-scene-2.txt`
- #30 scene 4 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 4: Error: unknown time "morning". Use one of: dawn day dusk night monsoon sepia | `requests/0030-nemotron-3.5-super-vl-120b-a12b-scene-4.txt`
- #35 scene 7 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 7: Error: unknown fx "flame". Use one of: wiring rain snow fireflies leaves bubbles confetti smoke fire sparkle burst ripples speed ray arrow mark tag say think zoom split bars count timeline ring cross zzz notes hearts dim stone crust crystals evaporate splash lightning wind dust sunrays flow | `requests/0035-nemotron-3.5-super-vl-120b-a12b-scene-7.txt`
- #41 scene 4 | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 4: Error: unknown thing "flame". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money_bag chest kite dhol ball bag umbrella ladd | `requests/0041-nemotron-3.5-super-vl-120b-a12b-scene-4.txt`
- #45 scene 4 | z-ai/glm-5.3-flash key 1 | rejected | scene 4: Error: unknown time "morning". Use one of: dawn day dusk night monsoon sepia | `requests/0045-glm-5.3-flash-scene-4.txt`
- #51 scene 3 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 3 rewrite: Error: unknown thing "hot air balloon". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money_bag chest kite dhol ball | `requests/0051-nemotron-3.5-super-vl-120b-a12b-scene-3-rewrite.txt`
- #52 scene 7 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 7 rewrite: SyntaxError: Unexpected token ')' | `requests/0052-nemotron-3.5-super-vl-120b-a12b-scene-7-rewrite.txt`
- #57 scene 7 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 7 rewrite: SyntaxError: Unexpected token ')' | `requests/0057-nemotron-3.5-super-vl-120b-a12b-scene-7-rewrite.txt`
- #60 scene 7 rewrite | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=300) | `requests/0060-glm-5.3-flash-scene-7-rewrite.txt`

## Warnings
```
none
```

## End of the log
```
08:33:17 #60 error | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=300)
08:33:17 #60 ended | HTTP None | 300.2 s | 0 reply characters | finish: None
08:33:17 [order] z-ai/glm-5.3-flash sent no reply: rests 120 seconds
08:33:17 [parallel] 6: no reply | HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=300)
08:33:17 [parallel] 6 | thinkingmachines/inkling-2-small
08:33:17 #62 sent | scene 7 rewrite | nvidia | key 2 | thinkingmachines/inkling-2-small
08:33:52 #62 ended | HTTP 200 | 35.2 s | 727 reply characters | finish: stop
08:33:52 #62 accepted | scene 7 rewrite
08:33:52 [parallel] accepted: 6 | 727 characters
08:33:52 [review] asking qwen/qwen3.8-27b
08:33:52 [parallel] scene 8 score 2.0 | Change the flame shape to a perfect sphere in the final panel.; Remove the teardrop shape from the 'गोल आग' panel.; Ensure the flame in the last frame is clearly round, not pointed.
08:33:52 [parallel] scene 5 score 7.0 | Make the rising yellow particles clearly loop back down to the base to show the cycle.; Add a small downward arrow or label for the cool air replacement.; Reduce particle clutter around the candle bod
08:33:52 #63 sent | picture review | groq | groq key | qwen/qwen3.8-27b
08:33:52 [parallel] scene 1 score 8.0 | Make the flame noticeably larger in the final frame to show clear growth over time.; Remove the Hindi text labels to keep the visual clean and self-explanatory.
08:33:52 [parallel] scene 3 score 7.0 | Make the rising arrow and dots larger and more prominent to clearly show upward movement.; Add a few more distinct, rising smoke puffs in the middle and end frames to emphasize the air rising.; Ensure
08:33:53 #63 ended | HTTP 200 | 0.4 s | 359 reply characters | finish: stop
08:33:53 #63 accepted | picture review: {"score": 8, "fixes": ["Make the planet's 'up' arrow consistent in all frames to avoid confusion.", "Ensure the astronaut's rotation is smooth and clearly demonstrates the lack of gravity.", "Add a subtle motion blur to the astronaut to emphasize the floating effect.", "Clarify the t
08:33:53 [parallel] scene 7 score 8.0 | Make the planet's 'up' arrow consistent in all frames to avoid confusion.; Ensure the astronaut's rotation is smooth and clearly demonstrates the lack of gravity.; Add a subtle motion blur to the astr
08:33:53 [parallel] 7 | nvidia/nemotron-3.5-super-vl-120b-a12b
08:33:53 #64 sent | scene 8 rewrite | nvidia | key 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
08:35:38 #64 ended | HTTP 200 | 105.3 s | 785 reply characters | finish: stop
08:35:38 #64 accepted | scene 8 rewrite
08:35:38 [parallel] accepted: 7 | 785 characters
08:35:38 [review] asking qwen/qwen3.8-27b
08:35:38 #65 sent | picture review | groq | groq key | qwen/qwen3.8-27b
08:35:39 #65 ended | HTTP 200 | 0.4 s | 273 reply characters | finish: stop
08:35:39 #65 accepted | picture review: {"score": 3, "fixes": ["Make the flame a perfect sphere, not a teardrop with a separate circle on top.", "Remove the yellow circle floating above the flame in the final frame.", "Ensure the flame shape is consistently spherical in the 'end' frame to match the narration."]}
08:35:39 [parallel] scene 8 score 3.0 | Make the flame a perfect sphere, not a teardrop with a separate circle on top.; Remove the yellow circle floating above the flame in the final frame.; Ensure the flame shape is consistently spherical 
08:35:39 [library] library used in 9 of 9 scenes as written | places 9, people 1, animals 0, objects 8, effects 19
08:35:39 [parallel] ready: मोमबत्ती की आग ऊपर क्यों जाती है? | 30 min
08:35:39 [quality] scene 1 score 8.0
08:35:39 [quality] scene 2 score 8.0
08:35:39 [quality] scene 3 score 7.0
08:35:39 [quality] scene 4 score 7.0
08:35:39 [quality] scene 5 score 7.0
08:35:39 [quality] scene 6 score 7.0
08:35:39 [quality] scene 7 score 8.0
08:35:40 [quality] scene 8 score 3.0
08:35:40 [quality] scene 9 score 8.0
08:35:40 [quality] review passed | 9 of 9 scenes seen
```
