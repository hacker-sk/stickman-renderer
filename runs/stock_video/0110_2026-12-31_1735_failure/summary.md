# Run #0110: Stock Video: FAILURE

- Title: Stock Video v2: more libraries, browser fetch for download-only sites…
- Trigger: push (event push, by hacker-sk)
- Started: 31 Dec 2026 17:35 IST, took 1m 51s
- Branch / commit: main / b3485ca
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52961389515 (run number 3, attempt 1)
- Failed step: Install Python packages
- Times inside the .log files are UTC

## Jobs and steps

### make: failure (1m 47s, runner: GitHub Actions 1000002137)
- ✅ Set up job (2s)
- ✅ Run actions/checkout@v4 (5s)
- ✅ Run actions/setup-python@v5 (16s)
- ✅ Run actions/cache@v4 (3s)
- ✅ Run actions/cache@v4 (2s)
- ✅ Install ffmpeg and fonts (3s)
- ❌ Install Python packages (1m 11s)
- ⏭️ Run actions/cache@v4 (0s)
- ⏭️ Make the video (0s)
- ✅ Run actions/upload-artifact@v4 (0s)
- ⏭️ Keep a copy as a release (0s)
- ✅ Save the short report in the repo (0s)
- ⏭️ Post Run actions/cache@v4 (0s)
- ⏭️ Post Run actions/cache@v4 (0s)
- ⏭️ Post Run actions/setup-python@v5 (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/cache@v4, actions/checkout@v4, actions/setup-python@v5, actions/upload-artifact@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- failure: Process completed with exit code 1.

## Error lines (last 40)
~~~
01_make.log:712: 12:06:53 Error: Installation process exited with code: 100
01_make.log:713: 12:06:53 ##[error]Process completed with exit code 1.
~~~

## Around the failure in 01_make

~~~
12:06:52 Reading package lists...
12:06:53 Building dependency tree...
12:06:53 Reading state information...
12:06:53 libatk-bridge2.0-0t64 is already the newest version (2.52.0-1build1).
12:06:53 libatk-bridge2.0-0t64 set to manually installed.
12:06:53 libatk1.0-0t64 is already the newest version (2.52.0-1build1).
12:06:53 libatk1.0-0t64 set to manually installed.
12:06:53 libatspi2.0-0t64 is already the newest version (2.52.0-1build1).
12:06:53 libatspi2.0-0t64 set to manually installed.
12:06:53 libcairo2 is already the newest version (1.18.0-3build1).
12:06:53 libcairo2 set to manually installed.
12:06:53 libdrm2 is already the newest version (2.4.125-1ubuntu0.1~24.04.2).
12:06:53 libdrm2 set to manually installed.
12:06:53 libgbm1 is already the newest version (25.2.8-0ubuntu0.24.04.5).
12:06:53 libgbm1 set to manually installed.
12:06:53 libglib2.0-0t64 is already the newest version (2.80.0-6ubuntu3.10).
12:06:53 libglib2.0-0t64 set to manually installed.
12:06:53 libnspr4 is already the newest version (2:4.35-1.1build1).
12:06:53 libnspr4 set to manually installed.
12:06:53 libnss3 is already the newest version (2:3.98-1ubuntu0.3).
12:06:53 libnss3 set to manually installed.
12:06:53 libx11-6 is already the newest version (2:1.8.7-1ubuntu0.1).
12:06:53 libx11-6 set to manually installed.
12:06:53 libxcb1 is already the newest version (1.15-1ubuntu2).
12:06:53 libxcb1 set to manually installed.
12:06:53 libxcomposite1 is already the newest version (1:0.4.5-1build3).
12:06:53 libxcomposite1 set to manually installed.
12:06:53 libxdamage1 is already the newest version (1:1.1.6-1build1).
12:06:53 libxdamage1 set to manually installed.
12:06:53 libxext6 is already the newest version (2:1.3.4-1build2).
12:06:53 libxext6 set to manually installed.
12:06:53 libxfixes3 is already the newest version (1:6.0.0-2build1).
12:06:53 libxfixes3 set to manually installed.
12:06:53 libxkbcommon0 is already the newest version (1.6.0-1build1).
12:06:53 libxkbcommon0 set to manually installed.
12:06:53 libxrandr2 is already the newest version (2:1.5.2-2build1).
12:06:53 libxrandr2 set to manually installed.
12:06:53 xvfb is already the newest version (2:21.1.12-1ubuntu1.9).
12:06:53 fonts-noto-color-emoji is already the newest version (2.047-0ubuntu0.24.04.1).
12:06:53 libfontconfig1 is already the newest version (2.15.0-1.1ubuntu2).
12:06:53 libfontconfig1 set to manually installed.
12:06:53 libfreetype6 is already the newest version (2.13.2+dfsg-1ubuntu0.2).
12:06:53 libfreetype6 set to manually installed.
12:06:53 fonts-liberation is already the newest version (1:2.1.5-3).
12:06:53 fonts-liberation set to manually installed.
12:06:53 You might want to run 'apt --fix-broken install' to correct these.
12:06:53 The following packages have unmet dependencies:
12:06:53  dbus : Depends: libdbus-1-3 (= 1.14.10-4ubuntu4.1) but 1.14.10-4ubuntu4.2 is to be installed
12:06:53  dbus-bin : Depends: libdbus-1-3 (= 1.14.10-4ubuntu4.1) but 1.14.10-4ubuntu4.2 is to be installed
12:06:53  dbus-daemon : Depends: libdbus-1-3 (= 1.14.10-4ubuntu4.1) but 1.14.10-4ubuntu4.2 is to be installed
12:06:53  fonts-noto-core : Depends: fonts-noto-mono but it is not going to be installed
12:06:53  libasound2t64 : Depends: libasound2-data (>= 1.2.11-1ubuntu0.6) but 1.2.11-1ubuntu0.5 is to be installed
12:06:53  libpangocairo-1.0-0 : Depends: libpango-1.0-0 (= 1.52.1+ds-1build1) but 1.52.1+ds-1ubuntu0.24.04.1 is to be installed
12:06:53  libpangoft2-1.0-0 : Depends: libpango-1.0-0 (= 1.52.1+ds-1build1) but 1.52.1+ds-1ubuntu0.24.04.1 is to be installed
12:06:53  xfonts-cyrillic : Depends: xfonts-utils but it is not going to be installed
12:06:53  xfonts-scalable : Depends: xfonts-utils but it is not going to be installed
12:06:53 E: Unmet dependencies. Try 'apt --fix-broken install' with no packages (or specify a solution).
12:06:53 Failed to install browsers
12:06:53 Error: Installation process exited with code: 100
12:06:53 ##[error]Process completed with exit code 1.
~~~
