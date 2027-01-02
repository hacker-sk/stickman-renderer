# Stock Video, last run


## Stock test: footage + 2 pictures

Length 9.5 s, genre comedy, music 

| scene | seconds | footage | layers and sounds |
|---|---|---|---|
| 1 | 2.0 | pixabay video |  |
| 2 | 1.8 | direct photo |  |
| 3 | 2.9 | direct photo |  |
| 4 | 2.8 | klipy meme |  |

Footage scores:
- an alarm clock ringing early in the morning: best 9/10 (pixabay), 9 options compared
- tv screen green screen with a flat green area: best 9/10 (pixabay), 12 options compared
- A person waking up with wide eyes in bed, mimicking the shoc: best 8/10 (klipy), 7 options compared
- A classic meme showing someone realizing something briefly b: best 9/10 (klipy), 7 options compared

Cuts:
- scene 1: 2.0 s, 1 shots from 1 clips
- scene 2: 1.8 s, 1 shots from 1 clips
- scene 3: 2.9 s, 1 shots from 1 clips
- scene 4: 2.8 s, 1 shots from 1 clips

Frames and overlays: green:tv x1, phone x1

Where the time went (library searches run side by side, and a website search includes its page loads):

| step | calls | failed | total s | longest s |
|---|---|---|---|---|
| website page | 19 | 0 | 209 | 25.4 |
| ffmpeg | 43 | 0 | 63 | 13.8 |
| Gemini | 10 | 0 | 60 | 7.9 |
| library loc | 1 | 1 | 30 | 30.1 |
| website search | 1 | 0 | 13 | 13.4 |
| word timing | 1 | 0 | 9 | 9.0 |
| library archive_video | 1 | 0 | 5 | 5.5 |
| voice | 1 | 0 | 4 | 3.5 |
| library wikimedia_video | 9 | 0 | 3 | 0.7 |
| download | 9 | 0 | 3 | 1.6 |
| library coverr | 8 | 0 | 3 | 0.4 |
| library klipy | 5 | 0 | 2 | 0.8 |
| library pixabay_video | 8 | 0 | 2 | 0.3 |
| library unsplash | 3 | 0 | 2 | 0.6 |
| library openverse | 3 | 0 | 1 | 0.5 |
| library wikimedia_photo | 4 | 0 | 1 | 0.5 |
| library pixabay_photo | 3 | 0 | 1 | 0.4 |
| library giphy | 5 | 0 | 1 | 0.2 |
| library humor_api | 1 | 1 | 0 | 0.5 |

Slowest single steps:
- 30.1 s, library loc tv screen green screen
- 25.4 s, website page https://tenor.com/search/futurama-fry-meme-squinting-gifs
- 19.2 s, website page https://tenor.com/search/man-turning-over-in-bed-sleeping-gifs
- 15.5 s, website page https://coverr.co/s?q=alarm%20clock%20bedroom
- 15.3 s, website page https://coverr.co/s?q=man%20pulling%20blanket%20over%20head
- 14.5 s, website page https://coverr.co/s?q=surprised%20pikachu%20face%20meme
- 14.0 s, website page https://gifer.com/en/gifs/futurama-fry-meme-squinting
- 13.8 s, ffmpeg video.mp4
- 13.4 s, website search video "tv screen green screen"
- 13.2 s, website page https://coverr.co/s?q=man%20turning%20over%20in%20bed%20sleeping
- 13.2 s, website page https://gifer.com/en/gifs/man-turning-over-in-bed-sleeping
- 12.2 s, website page https://mixkit.co/free-stock-video/man-turning-over-in-bed-sleeping/

Seconds per scene: 1: 47, 2: 72, 3: 59, 4: 170

Whole run so far: 6.1 min. Every step and every warning: run_log.txt.

Automatic frames: on. Silent scenes: none

Warnings (5):
- loc: HTTPSConnectionPool(host='www.loc.gov', port=443): Read timed out. (read timeout=30)
- humor_api: 402 Client Error: Payment Required for url: https://api.humorapi.com/memes/search?api-key=***&keywords=surprised+pikachu+face+meme&number=4
- no literal footage: scene 4, used other footage: klipy
- coverr_web: skipped files from ak.picdn.net
- mixkit: skipped files from video-previews.elements.envatousercontent.com
