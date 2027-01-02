# Code reel debug
Run 28, attempt 1, commit 103dda4a
58 requests, 18 with a problem

## By model
- groq qwen/qwen3.8-27b: 15 requests (15 accepted), 0 empty or cut off, average 1 s
- nvidia GET models: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia deepseek-ai/deepseek-v4.1-flash: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia minimaxai/minimax-m3.1-flash: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia moonshotai/kimi-k3.1-pro: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-bolt-e4b: 1 requests (1 failed), 0 empty or cut off, average 90 s
- nvidia nvidia/nemotron-3.5-lightning-30b-a3b: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b: 21 requests (1 HTTP 503, 18 accepted, 1 rejected, 1 replied), 0 empty or cut off, average 135 s
- nvidia poolside/laguna-xs-2.1: 1 requests (1 replied), 0 empty or cut off, average 0 s
- nvidia qwen/qwen3.5-397b-a17b: 1 requests (1 HTTP 410), 0 empty or cut off, average 0 s
- nvidia qwen/qwen4-35b-a3b: 1 requests (1 replied), 0 empty or cut off, average 1 s
- nvidia stepfun-ai/step-5-preview: 2 requests (2 failed), 0 empty or cut off, average 90 s
- nvidia thinkingmachines/inkling-2-mini: 2 requests (1 HTTP 503, 1 replied), 0 empty or cut off, average 0 s
- nvidia thinkingmachines/inkling-2-small: 3 requests (3 failed), 0 empty or cut off, average 90 s
- nvidia z-ai/glm-5.3-flash: 3 requests (3 failed), 0 empty or cut off, average 90 s

## Top failure reasons by model
- nvidia deepseek-ai/deepseek-v4.1-flash
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} (#16)
- nvidia minimaxai/minimax-m3.1-flash
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#7, #24)
- nvidia moonshotai/kimi-k3.1-pro
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#4, #21)
- nvidia nvidia/nemotron-3.5-bolt-e4b
  - 1× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#9)
- nvidia nvidia/nemotron-3.5-super-vl-120b-a12b
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#12)
  - 1× rejected: scene 7: bg must be one of: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave mandir mandap mela cricket_g (#27)
- nvidia qwen/qwen3.5-397b-a17b
  - 1× HTTP 410: {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} (#19)
- nvidia stepfun-ai/step-5-preview
  - 2× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#5, #22)
- nvidia thinkingmachines/inkling-2-mini
  - 1× HTTP 503: {"error":{"message":"content safety screening is temporarily unavailable"}} (#14)
- nvidia thinkingmachines/inkling-2-small
  - 3× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#6, #17, #23)
- nvidia z-ai/glm-5.3-flash
  - 3× failed: ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) (#3, #13, #20)

## By step, in order of the requests
- **model list**: #1 GET models key 1: replied
- **start check**: #2 nemotron-3.5-super-vl-120b-a12b key 1: replied → #3 glm-5.3-flash key 1: failed → #4 kimi-k3.1-pro key 1: failed → #5 step-5-preview key 1: failed → #6 inkling-2-small key 1: failed → #7 minimax-m3.1-flash key 1: failed → #8 nemotron-3.5-lightning-30b-a3b key 1: replied → #9 nemotron-3.5-bolt-e4b key 1: failed → #10 qwen4-35b-a3b key 1: replied → #11 nemotron-3-nano-omni-30b-a3b-reasoning key 1: replied → #12 nemotron-3.5-super-vl-120b-a12b key 1: HTTP 503 → #13 glm-5.3-flash key 1: failed → #14 inkling-2-mini key 1: HTTP 503 → #15 inkling-2-mini key 1: replied → #16 deepseek-v4.1-flash key 1: HTTP 410 → #17 inkling-2-small key 1: failed → #18 laguna-xs-2.1 key 1: replied → #19 qwen3.5-397b-a17b key 1: HTTP 410 → #20 glm-5.3-flash key 1: failed → #21 kimi-k3.1-pro key 1: failed → #22 step-5-preview key 1: failed → #23 inkling-2-small key 1: failed → #24 minimax-m3.1-flash key 1: failed
- **script**: #25 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **script critic**: #26 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **storyboard**: #27 nemotron-3.5-super-vl-120b-a12b key 1: rejected → #28 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 1**: #29 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 2**: #30 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 3**: #31 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 4**: #32 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **picture review**: #33 qwen3.8-27b groq key: accepted → #35 qwen3.8-27b groq key: accepted → #37 qwen3.8-27b groq key: accepted → #39 qwen3.8-27b groq key: accepted → #41 qwen3.8-27b groq key: accepted → #43 qwen3.8-27b groq key: accepted → #44 qwen3.8-27b groq key: accepted → #46 qwen3.8-27b groq key: accepted → #47 qwen3.8-27b groq key: accepted → #48 qwen3.8-27b groq key: accepted → #53 qwen3.8-27b groq key: accepted → #54 qwen3.8-27b groq key: accepted → #55 qwen3.8-27b groq key: accepted → #56 qwen3.8-27b groq key: accepted → #58 qwen3.8-27b groq key: accepted
- **scene 5**: #34 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 6**: #36 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 7**: #38 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 8**: #40 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 9**: #42 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 10**: #45 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 5 rewrite**: #49 nemotron-3.5-super-vl-120b-a12b key 1: accepted → #57 nemotron-3.5-super-vl-120b-a12b key 1: accepted
- **scene 8 rewrite**: #50 nemotron-3.5-super-vl-120b-a12b key 2: accepted
- **scene 9 rewrite**: #51 nemotron-3.5-super-vl-120b-a12b key 3: accepted
- **scene 10 rewrite**: #52 nemotron-3.5-super-vl-120b-a12b key 2: accepted

## Every problem
- #3 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0003-glm-5.3-flash-start-check.txt`
- #4 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0004-kimi-k3.1-pro-start-check.txt`
- #5 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0005-step-5-preview-start-check.txt`
- #6 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0006-inkling-2-small-start-check.txt`
- #7 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0007-minimax-m3.1-flash-start-check.txt`
- #9 start check | nvidia/nemotron-3.5-bolt-e4b key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0009-nemotron-3.5-bolt-e4b-start-check.txt`
- #12 start check | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0012-nemotron-3.5-super-vl-120b-a12b-start-check.txt`
- #13 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0013-glm-5.3-flash-start-check.txt`
- #14 start check | thinkingmachines/inkling-2-mini key 1 | HTTP 503 | {"error":{"message":"content safety screening is temporarily unavailable"}} | `requests/0014-inkling-2-mini-start-check.txt`
- #16 start check | deepseek-ai/deepseek-v4.1-flash key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'deepseek-ai/deepseek-v4.1-flash' has reached its end of life on 2026-11-16T08:00:00Z and is no longer available."} | `requests/0016-deepseek-v4.1-flash-start-check.txt`
- #17 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0017-inkling-2-small-start-check.txt`
- #19 start check | qwen/qwen3.5-397b-a17b key 1 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'qwen/qwen3.5-397b-a17b' has reached its end of life on 2026-07-27T00:00:00Z and is no longer available."} | `requests/0019-qwen3.5-397b-a17b-start-check.txt`
- #20 start check | z-ai/glm-5.3-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0020-glm-5.3-flash-start-check.txt`
- #21 start check | moonshotai/kimi-k3.1-pro key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0021-kimi-k3.1-pro-start-check.txt`
- #22 start check | stepfun-ai/step-5-preview key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0022-step-5-preview-start-check.txt`
- #23 start check | thinkingmachines/inkling-2-small key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0023-inkling-2-small-start-check.txt`
- #24 start check | minimaxai/minimax-m3.1-flash key 1 | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0024-minimax-m3.1-flash-start-check.txt`
- #27 storyboard | nvidia/nemotron-3.5-super-vl-120b-a12b key 1 | rejected | storyboard: scene 7: bg must be one of: village courtyard chai_stall bazaar city room classroom rooftop field forest river ghat mountains desert underwater space lab palace station kitchen cave mandir mandap mela cricket_ground courtroom bank police_station library_room gameshow panchayat train_coac | `requests/0027-nemotron-3.5-super-vl-120b-a12b-storyboard.txt`

## Warnings
```
none
```

## End of the log
```
03:19:32 #49 accepted | scene 5 rewrite
03:19:32 [parallel] accepted: 4 | 874 characters
03:19:32 [review] asking qwen/qwen3.8-27b
03:19:32 #55 sent | picture review | groq | groq key | qwen/qwen3.8-27b
03:19:33 #55 ended | HTTP 200 | 0.6 s | 340 reply characters | finish: stop
03:19:33 #55 accepted | picture review: {"score": 4, "fixes": ["Add a clear visual of food being retrieved from a distance (e.g., a thrown net or lasso).", "Show the man actively moving away from the animal in the final frame.", "Remove the small, unreadable text labels in the top corners.", "Make the 'dangerous animal' lo
03:19:38 #52 ended | HTTP 200 | 106.0 s | 838 reply characters | finish: stop
03:19:38 #52 accepted | scene 10 rewrite
03:19:38 [parallel] accepted: 9 | 838 characters
03:19:38 [parallel] scene 8 score 8.0 | Make the 'दुनिया' (world) change more distinct, like a globe or city skyline, not just a scroll.; Add a visual representation of 'language' (e.g., speech bubbles) in the first panel.; Ensure the group
03:19:38 [parallel] scene 9 score 7.0 | Make the ball in the first frame clearly in the character's hand, not floating on the floor.; Ensure the notebook is held in the hand in the final frame, not just hugged against the chest.; Remove the
03:19:38 [parallel] scene 5 score 4.0 | Add a clear visual of food being retrieved from a distance (e.g., a thrown net or lasso).; Show the man actively moving away from the animal in the final frame.; Remove the small, unreadable text labe
03:20:10 [review] asking qwen/qwen3.8-27b
03:20:10 #56 sent | picture review | groq | groq key | qwen/qwen3.8-27b
03:20:11 #56 ended | HTTP 200 | 0.6 s | 346 reply characters | finish: stop
03:20:11 #56 accepted | picture review: {"score": 7, "fixes": ["Make the phone clearly a 'weapon' (e.g., glowing, emitting light, or striking the sword) to visually link it to the narration.", "Add a dynamic action, like the phone pushing the sword back, to show it as a powerful force.", "Ensure the Hindi text 'इतिहास' and
03:20:11 [parallel] scene 10 score 7.0 | Make the phone clearly a 'weapon' (e.g., glowing, emitting light, or striking the sword) to visually link it to the narration.; Add a dynamic action, like the phone pushing the sword back, to show it 
03:20:11 [parallel] 4 | nvidia/nemotron-3.5-super-vl-120b-a12b
03:20:11 #57 sent | scene 5 rewrite | nvidia | key 1 | nvidia/nemotron-3.5-super-vl-120b-a12b
03:23:25 #57 ended | HTTP 200 | 194.1 s | 711 reply characters | finish: stop
03:23:25 #57 accepted | scene 5 rewrite
03:23:25 [parallel] accepted: 4 | 711 characters
03:23:25 [review] asking qwen/qwen3.8-27b
03:23:25 #58 sent | picture review | groq | groq key | qwen/qwen3.8-27b
03:23:26 #58 ended | HTTP 200 | 0.8 s | 345 reply characters | finish: stop
03:23:26 #58 accepted | picture review: {"score": 4, "fixes": ["Add a visible projectile (arrow) hitting the animal to show 'taking from afar'.", "Show the animal falling or reacting to the hit to confirm the action.", "Remove the static spear standing in the ground; it contradicts the 'from afar' action.", "Add motion lin
03:23:26 [parallel] scene 5 score 4.0 | Add a visible projectile (arrow) hitting the animal to show 'taking from afar'.; Show the animal falling or reacting to the hit to confirm the action.; Remove the static spear standing in the ground; 
03:23:26 [library] library used in 10 of 10 scenes as written | places 10, people 10, animals 2, objects 14, effects 8
03:23:26 [parallel] ready: कंधा बदल गया इतिहास | 24 min
03:23:26 [quality] scene 1 score 8.0
03:23:26 [quality] scene 2 score 8.0
03:23:26 [quality] scene 3 score 7.0
03:23:26 [quality] scene 4 score 7.0
03:23:27 [quality] scene 5 score 4.0
03:23:27 [quality] scene 6 score 8.0
03:23:27 [quality] scene 7 score 9.0
03:23:27 [quality] scene 8 score 8.0
03:23:27 [quality] scene 9 score 7.0
03:23:27 [quality] scene 10 score 7.0
03:23:27 [quality] review passed | 10 of 10 scenes seen
```
