# Run #0150: Stock Video: CANCELLED

- Title: Stock Video: animated text banners, background sounds play once, sad …
- Trigger: push (event push, by hacker-sk)
- Started: 02 Jan 2027 11:23 IST, took 146m 9s
- Branch / commit: main / 284dc2c
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/53256709570 (run number 10, attempt 1)
- Failed step: Make the video
- Times inside the .log files are UTC

## Jobs and steps

### make: cancelled (146m 6s, runner: GitHub Actions 1000002597)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (11s)
- ✅ Run actions/setup-python@v5 (16s)
- ✅ Run actions/cache@v4 (5s)
- ✅ Run actions/cache@v4 (2s)
- ✅ Install ffmpeg and fonts (7s)
- ✅ Install Python packages (58s)
- ✅ Run actions/cache@v4 (16s)
- 🚫 Make the video (143m 52s)
- ✅ Run actions/upload-artifact@v4 (1s)
- ⏭️ Keep a copy as a release (0s)
- ✅ Save the short report and the run log in the repo (12s)
- ⏭️ Post Run actions/cache@v4 (0s)
- ⏭️ Post Run actions/cache@v4 (0s)
- ⏭️ Post Run actions/cache@v4 (0s)
- ⏭️ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- failure: The run was canceled by @hacker-sk.
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- failure: The operation was canceled.

## Artifacts
- stock-video (55906 bytes)

## Error lines (last 40)
~~~
01_make.part01.log:941: 06:00:01 [stock] [  4:20.9] warning: sound openverse: 429 Client Error: Too Many Requests for url: https://api.openverse.org/v1/audio/?q=sad+flute&page_size=10
01_make.part02.log:130: 06:09:55 [stock] [ 14:15.5] warning: openverse: 429 Client Error: Too Many Requests for url: https://api.openverse.org/v1/images/?q=indian+young+man+confused+face&page_size=5
01_make.part03.log:32: 06:33:27 [stock] [ 37:47.6] warning: humor_api: 402 Client Error: Payment Required for url: https://api.humorapi.com/memes/search?api-key=***&keywords=feeling+like+a+millionaire&number=4
01_make.part04.log:124: 07:01:52 [stock] [ 66:12.7] warning: coverr: 403 Client Error: Forbidden for url: https://api.coverr.co/videos?query=bodybuilding+competition+winner&page_size=4&urls=true
01_make.part06.log:919: 08:19:31 ##[error]The operation was canceled.
~~~

## Around the failure in 01_make

~~~
08:17:22 [stock] [141:42.0] start website page https://www.videezy.com/free-video/reality-meme
08:17:25 [stock] [141:45.6] done website page 3.6 s https://www.videezy.com/free-video/reality-meme 0 files
08:17:25 [stock] [141:45.6] start website page https://www.videezy.com/free-video/reality-meme?page=2
08:17:29 [stock] [141:49.1] done website page 3.6 s https://www.videezy.com/free-video/reality-meme?page=2 0 files
08:17:29 [stock] [141:49.2] start website page https://www.videezy.com/abstract/55085-health-scanning-by-augmented-reality-with-data
08:17:32 [stock] [141:52.9] done website page 3.7 s https://www.videezy.com/abstract/55085-health-scanning-by-augmented-reality-with-data 2 files
08:17:32 [stock] [141:52.9] start website page https://www.videezy.com/technology/37225-asian-elderly-couple-using-tablet-and-virtual-rea
08:17:36 [stock] [141:56.4] done website page 3.5 s https://www.videezy.com/technology/37225-asian-elderly-couple-using-tablet-and-virtual-rea 1 files
08:17:36 [stock] [141:56.4] done website search 68.0 s video "expectations vs reality meme" 5 results
08:17:36 [stock] [141:56.4] start website search meme "expectations vs reality meme"
08:17:36 [stock] [141:56.4] start website page https://gifer.com/en/gifs/expectations-vs-reality-meme
08:17:39 [stock] [141:59.8] done website page 3.4 s https://gifer.com/en/gifs/expectations-vs-reality-meme 81 files
08:17:39 [stock] [141:59.8] done website search 3.4 s meme "expectations vs reality meme" 6 results
08:17:41 [stock] [142:01.8] start Gemini Choose footage for one line of a video. Line: लेटे-लेटे सोचन
08:18:22 [stock] [142:42.3] done Gemini 40.5 s Choose footage for one line of a video. Line: लेटे-लेटे सोचन 
08:18:22 [stock] [142:42.3] warning: scene: nothing relevant found, showing words instead: A split screen showing a ripped fitness model on one side and a sleeping man with a beer belly on the other.
08:18:22 [stock] [142:42.5] library pixabay_photo 0.2 s "man looking at mirror belly" 3 results
08:18:22 [stock] [142:42.6] library wikimedia_photo 0.3 s "man looking at mirror belly" 0 results
08:18:22 [stock] [142:42.7] library unsplash 0.4 s "man looking at mirror belly" 3 results
08:18:23 [stock] [142:43.7] start Gemini Choose footage for one line of a video. Line: लेटे-लेटे सोचन
08:18:28 [stock] [142:48.6] done Gemini 4.9 s Choose footage for one line of a video. Line: लेटे-लेटे सोचन 
08:18:28 [stock] [142:48.7] library unsplash 0.1 s "man looking at mirror belly" 3 results
08:18:28 [stock] [142:48.7] library pixabay_photo 0.2 s "man looking at mirror belly" 3 results
08:18:28 [stock] [142:48.8] library giphy 0.3 s "man looking at mirror belly" 3 results
08:18:28 [stock] [142:48.9] library pixabay_video 0.3 s "man looking at mirror belly" 3 results
08:18:29 [stock] [142:48.9] library wikimedia_photo 0.3 s "man looking at mirror belly" 0 results
08:18:29 [stock] [142:49.0] library wikimedia_video 0.4 s "man looking at mirror belly" 0 results
08:18:29 [stock] [142:49.2] library klipy 0.6 s "man looking at mirror belly" 3 results
08:18:29 [stock] [142:49.2] start website search video "man looking at mirror belly"
08:18:29 [stock] [142:49.2] start website page https://isorepublic.com/?s=man%20looking%20at%20mirror%20belly&post_type=videos
08:18:34 [stock] [142:54.4] done website page 5.2 s https://isorepublic.com/?s=man%20looking%20at%20mirror%20belly&post_type=videos 0 files
08:18:34 [stock] [142:54.4] start website page https://isorepublic.com/media-tag/woman/
08:18:37 [stock] [142:57.6] done website page 3.2 s https://isorepublic.com/media-tag/woman/ 0 files
08:18:37 [stock] [142:57.6] start website page https://isorepublic.com/?s=mirror%20belly&post_type=videos
08:18:42 [stock] [143:02.2] done website page 4.6 s https://isorepublic.com/?s=mirror%20belly&post_type=videos 0 files
08:18:42 [stock] [143:02.2] start website page https://isorepublic.com/media-tag/woman/
08:18:45 [stock] [143:05.4] done website page 3.2 s https://isorepublic.com/media-tag/woman/ 0 files
08:18:45 [stock] [143:05.4] start website page https://isorepublic.com/?s=belly&post_type=videos
08:18:48 [stock] [143:08.5] done website page 3.2 s https://isorepublic.com/?s=belly&post_type=videos 0 files
08:18:48 [stock] [143:08.5] start website page https://isorepublic.com/photo/pregnant-belly/
08:18:51 [stock] [143:11.7] done website page 3.2 s https://isorepublic.com/photo/pregnant-belly/ 0 files
08:18:51 [stock] [143:11.8] start website page https://isorepublic.com/media-tag/woman/
08:18:55 [stock] [143:15.0] done website page 3.2 s https://isorepublic.com/media-tag/woman/ 0 files
08:18:55 [stock] [143:15.0] start website page https://www.splitshire.com/?s=man%20looking%20at%20mirror%20belly
08:19:02 [stock] [143:22.0] done website page 7.0 s https://www.splitshire.com/?s=man%20looking%20at%20mirror%20belly 29 files
08:19:02 [stock] [143:22.0] start website page https://mixkit.co/free-stock-video/man-looking-at-mirror-belly/
08:19:06 [stock] [143:26.3] done website page 4.3 s https://mixkit.co/free-stock-video/man-looking-at-mirror-belly/ 16 files
08:19:06 [stock] [143:26.3] start website page https://mixkit.co/free-stock-video/woman/
08:19:10 [stock] [143:30.0] done website page 3.7 s https://mixkit.co/free-stock-video/woman/ 30 files
08:19:10 [stock] [143:30.0] start website page https://mixkit.co/free-stock-video/man/
08:19:13 [stock] [143:33.9] done website page 3.9 s https://mixkit.co/free-stock-video/man/ 35 files
08:19:13 [stock] [143:33.9] start website page https://coverr.co/s?q=man%20looking%20at%20mirror%20belly
08:19:19 [stock] [143:39.8] done website page 6.0 s https://coverr.co/s?q=man%20looking%20at%20mirror%20belly 48 files
08:19:19 [stock] [143:39.8] done website search 50.7 s video "man looking at mirror belly" 8 results
08:19:19 [stock] [143:39.8] start website search meme "man looking at mirror belly"
08:19:19 [stock] [143:39.8] start website page https://tenor.com/search/man-looking-at-mirror-belly-gifs
08:19:23 [stock] [143:43.4] done website page 3.5 s https://tenor.com/search/man-looking-at-mirror-belly-gifs 68 files
08:19:23 [stock] [143:43.4] done website search 3.5 s meme "man looking at mirror belly" 6 results
08:19:24 [stock] [143:44.8] start Gemini Choose footage for one line of a video. Line: लेटे-लेटे सोचन
08:19:31 ##[error]The operation was canceled.
~~~

Debug files: see files.md in this folder
