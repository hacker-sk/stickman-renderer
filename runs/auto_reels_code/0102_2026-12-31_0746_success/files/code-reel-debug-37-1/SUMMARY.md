# Code reel debug
Run 37, attempt 1, commit ddca9827
60 requests, 19 with a problem

## By model
- groq qwen/qwen3.8-27b: 15 requests (15 accepted), 0 empty or cut off, average 1 s
- nvidia GET models: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia deepseek-ai/deepseek-v4.1-flash: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia minimaxai/minimax-m3.1-flash: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia moonshotai/kimi-k3.1-pro: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-bolt-e4b: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3.5-lightning-30b-a3b: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b: 23 requests (1 HTTP 502, 1 HTTP 503, 18 accepted, 2 rejected, 1 replied), 0 empty or cut off, average 69 s
- nvidia poolside/laguna-xs-2.1: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia qwen/qwen3.5-397b-a17b: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia qwen/qwen4-35b-a3b: 1 requests (1 replied), 0 empty or cut off, average 68 s
- nvidia stepfun-ai/step-5-preview: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia thinkingmachines/inkling-2-mini: 2 requests (1 HTTP 503, 1 replied), 0 empty or cut off, average 1 s
- nvidia thinkingmachines/inkling-2-small: 3 requests (1 HTTP 503, 1 HTTP 529, 1 replied), 0 empty or cut off, average 9 s
- nvidia z-ai/glm-5.3-flash: 3 requests (3 failed), 0 empty or cut off, average 90 s

## Top failure reasons by model
- nvidia deepseek-ai/deepseek-v4.1-flash
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} (#14)
- nvidia minimaxai/minimax-m3.1-flash
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#6, #23)
- nvidia moonshotai/kimi-k3.1-pro
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#5, #21)
- nvidia nvidia/nemotron-3.5-bolt-e4b
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#10)
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#16)
  - 1× HTTP 502: {"type":"about:blank","title":"Bad Gateway","status":502,"detail":"Upstream request failed."} (#29)
  - 1× rejected: Error: unknown thing "ice". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier te (#48)
  - 1× rejected: TypeError: T.step is not a function (#49)
- nvidia qwen/qwen3.5-397b-a17b
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} (#12)
- nvidia stepfun-ai/step-5-preview
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#4, #22)
- nvidia thinkingmachines/inkling-2-mini
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#18)
- nvidia thinkingmachines/inkling-2-small
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#19)
  - 1× HTTP 529: {"message":"Service temporarily overloaded","type":"Overloaded","code":529} (#30)
- nvidia z-ai/glm-5.3-flash
  - 3× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#3, #17, #20)

## By step, in order of the requests
- **model list**: #1 GET models key 1: replied
- **start check**: #2 nemotron-3.5-super-vl-120b-a12b key 1: replied → #3 glm-5.3-flash key 1: failed → #4 step-5-preview key 1: failed → #5 kimi-k3.1-pro key 1: failed → #6 minimax-m3.1-flash key 1: failed → #7 qwen4-35b-a3b key 1: replied → #8 inkling-2-small key 1: replied → #9 nemotron-3.5-lightning-30b-a3b key 1: replied → #10 nemotron-3.5-bolt-e4b key 1: failed → #11 inkling-2-mini key 1: replied → #12 qwen3.5-397b-a17b key 1: HTTP 410 → #13 nemotron-3-nano-omni-30b-a3b-reasoning key 1: replied → #14 deepseek-v4.1-flash key 1: HTTP 410 → #15 laguna-xs-2.1 key 1: replied → #16 nemotron-3.5-super-vl-120b-a12b key 1: HTTP 503 → #17 glm-5.3-flash key 1: failed → #18 inkling-2-mini key 1: HTTP 503 → #19 inkling-2-small key 1: HTTP 503 → #20 glm-5.3-flash key 1: failed → #21 kimi-k3.1-pro key 1: failed → #22 step-5-preview key 1: failed → #23 minimax-m3.1-flash key 1: failed
- **script**: #24 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **script critic**: #25 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **storyboard**: #26 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 1**: #27 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 2**: #28 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 3**: #29 nemotron-3.5-super-vl-120b-a12b key 3: HTTP 502 → #30 inkling-2-small key 3: HTTP 529 → #32 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **picture review**: #31 qwen3.8-27b groq key: accepted → #34 qwen3.8-27b groq key: accepted → #37 qwen3.8-27b groq key: accepted → #39 qwen3.8-27b groq key: accepted → #41 qwen3.8-27b groq key: accepted → #43 qwen3.8-27b groq key: accepted → #44 qwen3.8-27b groq key: accepted → #45 qwen3.8-27b groq key: accepted → #46 qwen3.8-27b groq key: accepted → #52 qwen3.8-27b groq key: accepted → #54 qwen3.8-27b groq key: accepted → #55 qwen3.8-27b groq key: accepted → #56 qwen3.8-27b groq key: accepted → #59 qwen3.8-27b groq key: accepted → #60 qwen3.8-27b groq key: accepted
- **scene 4**: #33 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 5**: #35 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 6**: #36 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 7**: #38 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 8**: #40 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 9**: #42 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 8 rewrite**: #47 nemotron-3.5-super-vl-120b-a12b key 1: accepted → #57 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 6 rewrite**: #48 nemotron-3.5-super-vl-120b-a12b key 2: rejected → #51 nemotron-3.5-super-vl-120b-a12b key 1: accepted → #58 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 5 rewrite**: #49 nemotron-3.5-super-vl-120b-a12b key 3: rejected → #53 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 4 rewrite**: #50 nemotron-3.5-super-vl-120b-a12b key 2: accepted

## Every problem
- #3 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0003-glm-5.3-flash-start-check.txt`
- #4 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0004-step-5-preview-start-check.txt`
- #5 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0005-kimi-k3.1-pro-start-check.txt`
- #6 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0006-minimax-m3.1-flash-start-check.txt`
- #10 start check | nvidia/nemotron-3.5-bolt-e4b key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0010-nemotron-3.5-bolt-e4b-start-check.txt`
- #12 start check | qwen/qwen3.5-397b-a17b key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} | `requests/0012-qwen3.5-397b-a17b-start-check.txt`
- #14 start check | deepseek-ai/deepseek-v4.1-flash key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} | `requests/0014-deepseek-v4.1-flash-start-check.txt`
- #16 start check | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0016-nemotron-3.5-super-vl-120b-a12b-start-check.txt`
- #17 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0017-glm-5.3-flash-start-check.txt`
- #18 start check | thinkingmachines/inkling-2-mini key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0018-inkling-2-mini-start-check.txt`
- #19 start check | thinkingmachines/inkling-2-small key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0019-inkling-2-small-start-check.txt`
- #20 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0020-glm-5.3-flash-start-check.txt`
- #21 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0021-kimi-k3.1-pro-start-check.txt`
- #22 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0022-step-5-preview-start-check.txt`
- #23 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0023-minimax-m3.1-flash-start-check.txt`
- #29 scene 3 | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | HTTP 502 | {"type":"about:blank","title":"Bad Gateway","status":502,"detail":"Upstream request failed."} | `requests/0029-nemotron-3.5-super-vl-120b-a12b-scene-3.txt`
- #30 scene 3 | thinkingmachines/inkling-2-small key 3 | HTTP 529 | {"message":"Service temporarily overloaded","type":"Overloaded","code":529} | `requests/0030-inkling-2-small-scene-3.txt`
- #48 scene 6 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 2 | rejected | scene 6 rewrite: Error: unknown thing "ice". Use one of: neuron rocky_planet diya lantern bulb candle matka chai kettle pot charpai table chair book clock hourglass bicycle auto bus train boat phone laptop tv radio magnifier telescope microscope flask coins money_bag chest kite dhol ball bag umbrell | `requests/0048-nemotron-3.5-super-vl-120b-a12b-scene-6-rewrite.txt`
- #49 scene 5 rewrite | nvidia/nemotron-3.5-super-vl-120b-a12b key 3 | rejected | scene 5 rewrite: TypeError: T.step is not a function | `requests/0049-nemotron-3.5-super-vl-120b-a12b-scene-5-rewrite.txt`

## Warnings
```
none
```

## End of the log
```
02:33:03 [parallel] scene 8 score 3.0 | Move the frog to the left in the final frame to show it hopping away.; Add a crouching pose in the middle frame to indicate the start of a jump.; Remove the static speed lines around the frog in all f
02:33:03 [parallel] scene 4 score 5.0 | Make sugar particles larger and distinct from white blood cells; Add arrows showing sugar moving from vessel into the cell; Remove white circles that look like white blood cells, not sugar; Show sugar
02:33:03 [parallel] scene 6 score 4.0 | Remove the Hindi speech bubble to avoid clutter and reliance on text.; Add visible ice blocks around the frog that melt into puddles over time.; Show the sun rising higher in the sky across the three 
02:33:19 [review] asking qwen/qwen3.8-27b
02:33:19 #56 sent | picture review | groq | groq key | qwen/qwen3.8-27b
02:33:19 #56 ended | HTTP 200 | 0.7 s | 344 reply characters | finish: stop
02:33:19 #56 accepted | picture review: {"score": 8, "fixes": ["Make the 'outside' ice crystals larger and more prominent to improve visibility.", "Ensure the 'inside' panel clearly shows zero ice crystals to reinforce the concept.", "Increase contrast between the cell membrane and the surrounding background.", "Add a subt
02:33:19 [parallel] scene 5 score 8.0 | Make the 'outside' ice crystals larger and more prominent to improve visibility.; Ensure the 'inside' panel clearly shows zero ice crystals to reinforce the concept.; Increase contrast between the cel
02:33:19 [parallel] 7 | nvidia/nemotron-3.5-super-vl-120b-a12b
02:33:19 #57 sent | scene 8 rewrite | nvidia | key 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
02:33:19 [parallel] 5 | nvidia/nemotron-3.5-super-vl-120b-a12b
02:33:19 #58 sent | scene 6 rewrite | nvidia | key 2 | nvidia/nemotron-3.5-super-vl-120b-a12b
02:34:50 #57 ended | HTTP 200 | 90.3 s | 874 reply characters | finish: stop
02:34:50 #57 accepted | scene 8 rewrite
02:34:50 [parallel] accepted: 7 | 874 characters
02:34:50 [review] asking qwen/qwen3.8-27b
02:34:50 #59 sent | picture review | groq | groq key | qwen/qwen3.8-27b
02:34:50 #59 ended | HTTP 200 | 0.6 s | 364 reply characters | finish: stop
02:34:50 #59 accepted | picture review: {"score": 4, "fixes": ["Remove the giant, floating eye from the frog's head in the middle frame.", "Show the frog in a dynamic jumping pose in the middle frame, not just sitting.", "Ensure the frog is fully visible and moving away in the final frame, not just cut off on the left.", "
02:34:52 #58 ended | HTTP 200 | 93.2 s | 918 reply characters | finish: stop
02:34:52 #58 accepted | scene 6 rewrite
02:34:52 [parallel] accepted: 5 | 918 characters
02:34:52 [parallel] scene 8 score 4.0 | Remove the giant, floating eye from the frog's head in the middle frame.; Show the frog in a dynamic jumping pose in the middle frame, not just sitting.; Ensure the frog is fully visible and moving aw
02:35:29 [review] asking qwen/qwen3.8-27b
02:35:29 #60 sent | picture review | groq | groq key | qwen/qwen3.8-27b
02:35:30 #60 ended | HTTP 200 | 1.6 s | 274 reply characters | finish: stop
02:35:30 #60 accepted | picture review: {"score": 4, "fixes": ["Remove the white square placeholders covering the frog's hands.", "Replace the speech bubble with a visual sunbeam or heat waves.", "Show the ice melting into puddles in the final frame.", "Make the sun visibly rise higher across the three frames."]}
02:35:30 [parallel] scene 6 score 4.0 | Remove the white square placeholders covering the frog's hands.; Replace the speech bubble with a visual sunbeam or heat waves.; Show the ice melting into puddles in the final frame.; Make the sun vis
02:35:30 [library] library used in 9 of 9 scenes as written | places 9, people 0, animals 7, objects 10, effects 20
02:35:30 [parallel] ready: बर्फ में जमा मेंढक फिर कैसे जिंदा होता है? | 15 min
02:35:31 [quality] scene 1 score 7.0
02:35:31 [quality] scene 2 score 8.0
02:35:31 [quality] scene 3 score 8.0
02:35:31 [quality] scene 4 score 5.0
02:35:31 [quality] scene 5 score 8.0
02:35:31 [quality] scene 6 score 4.0
02:35:31 [quality] scene 7 score 7.0
02:35:31 [quality] scene 8 score 4.0
02:35:31 [quality] scene 9 score 9.0
02:35:31 [quality] review passed | 9 of 9 scenes seen
```
