# Auto reel debug
69 requests, 14 with a problem

## By model
- api.cloudflare.com @cf/black-forest-labs/flux-2-klein-4b: 2 HTTP 400, 20 ok
- api.groq.com openai/gpt-oss-120b: 1 ok
- catbox.moe api.php: 1 failed
- generativelanguage.googleapis.com gemini-3.8-flash-tts: 1 ok
- image.pollinations.ai wide.%20A%20black%20sedan%20with%20a%20dented%20front%20bumper%20faces%20left%20under%20one%20bright%20pump%20light.%20The%20driver%20seat%20is%20empty.%20Petrol%20pump%20forecourt%20at%20night%2C%20empty%20concrete%20island%2C%20one%20overhead%20bulb%20above%20the%20car.%20Charcoal%20and%20slate%20grey%20night%20with%20a%20warm%20cream%20pool%20under%20the%20bulb%2C%20taupe%20concrete%2C%20steel%20blue%20accent%20in%20shadows.%20Lonely%20and%20still.%20A%20refined%20minimalist%202D%20storybook%20illustration%2C%20sophisticated%20editorial%20illustration%20aesthetic%2C%20simplified%20organic%20shapes%2C%20clean%20slightly%20imperfect%20outlines%2C%20expressive%20visual%20silhouettes%2C%20restrained%20flat%20palette%20of%20charcoal%2C%20warm%20cream%2C%20taupe%20and%20slate%20grey%2C%20subtle%20paper%20grain%20texture%2C%20atmospheric%20environments%2C%20large%20intentional%20shadow%20shapes%2C%20balanced%20negative%20space%2C%20cinematic%20composition%2C%20mature%20illustrated%20fiction%20book%20aesthetic.: 1 ok
- integrate.api.nvidia.com minimaxai/minimax-m3.1-flash: 2 failed
- integrate.api.nvidia.com models: 3 ok
- integrate.api.nvidia.com moonshotai/kimi-k3.1-pro: 2 failed
- integrate.api.nvidia.com nvidia/nemotron-3-nano-omni-30b-a3b-reasoning: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3-ultra-550b-a55b: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3.5-bolt-e4b: 1 failed
- integrate.api.nvidia.com nvidia/nemotron-3.5-lightning-30b-a3b: 1 ok
- integrate.api.nvidia.com nvidia/nemotron-3.5-super-vl-120b-a12b: 19 accepted, 1 ok, 1 rejected
- integrate.api.nvidia.com poolside/laguna-xs-2.1: 1 ok
- integrate.api.nvidia.com qwen/qwen4-35b-a3b: 1 ok
- integrate.api.nvidia.com stepfun-ai/step-5-preview: 2 failed
- integrate.api.nvidia.com thinkingmachines/inkling-2-mini: 1 ok
- integrate.api.nvidia.com thinkingmachines/inkling-2-small: 1 ok
- integrate.api.nvidia.com z-ai/glm-5.3: 1 HTTP 410
- integrate.api.nvidia.com z-ai/glm-5.3-flash: 1 failed, 1 ok
- openrouter.ai key: 1 ok
- uguu.se upload: 1 failed

## Every problem
- #2 z-ai/glm-5.3-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0002-glm-5.3-flash.txt`
- #7 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0007-kimi-k3.1-pro.txt`
- #8 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0008-step-5-preview.txt`
- #11 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0011-minimax-m3.1-flash.txt`
- #12 nvidia/nemotron-3.5-bolt-e4b | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=30) | `requests/0012-nemotron-3.5-bolt-e4b.txt`
- #16 z-ai/glm-5.3 | HTTP 410 | {"type":"about:blank","title":"Gone","status":410,"detail":"The model 'z-ai/glm-5.3' has reached its end of life on 2026-10-28T08:00:00Z and is no longer available."} | `requests/0016-glm-5.3.txt`
- #18 minimaxai/minimax-m3.1-flash | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0018-minimax-m3.1-flash.txt`
- #19 stepfun-ai/step-5-preview | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0019-step-5-preview.txt`
- #20 moonshotai/kimi-k3.1-pro | failed | ReadTimeout: HTTPSConnectionPool(host='integrate.api.nvidia.com', port=443): Read timed out. (read timeout=90) | `requests/0020-kimi-k3.1-pro.txt`
- #40 nvidia/nemotron-3.5-super-vl-120b-a12b | rejected | picture check: shots must have exactly 1 items | `requests/0040-nemotron-3.5-super-vl-120b-a12b.txt`
- #45 @cf/black-forest-labs/flux-2-klein-4b | HTTP 400 | {"errors":[{"message":"AiError: AiError: Your output has been flagged. Please choose another prompt / input image combination (7a1bcf92-b7ea-487d-af52-ceccdabe1ff4)","code":3030}],"success":false,"result":{},"messages":[]} | `requests/0045-flux-2-klein-4b.txt`
- #58 @cf/black-forest-labs/flux-2-klein-4b | HTTP 400 | {"errors":[{"message":"AiError: AiError: Your output has been flagged. Please choose another prompt / input image combination (a423aa4f-783f-4362-b61e-707638265096)","code":3030}],"success":false,"result":{},"messages":[]} | `requests/0058-flux-2-klein-4b.txt`
- #68 upload | failed | ConnectionError: HTTPSConnectionPool(host='uguu.se', port=443): Max retries exceeded with url: /upload?output=text (Caused by NameResolutionError("HTTPSConnection(host='uguu.se', port=443): Failed to resolve 'uguu.se' ([Errno -3] Temporary failure in name resolution)")) | `requests/0068-upload.txt`
- #69 api.php | failed | ConnectTimeout: HTTPSConnectionPool(host='catbox.moe', port=443): Max retries exceeded with url: /user/api.php (Caused by ConnectTimeoutError(<HTTPSConnection(host='catbox.moe', port=443) at 0x7f0ee2007dd0>, 'Connection to catbox.moe timed out. (connect timeout=300)')) | `requests/0069-api.php.txt`

## Warnings and errors in the log
```
none
```
