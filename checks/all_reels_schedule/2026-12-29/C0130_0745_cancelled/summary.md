# Run #C0130: All Reels Schedule: CANCELLED

- Title: All Reels Schedule
- Trigger: outside timer or manual (event workflow_dispatch, by hacker-sk)
- Started: 29 Dec 2026 07:45 IST, took 25m 7s
- Branch / commit: main / 1f63823
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52431672381 (run number 71, attempt 1)
- Failed step: Run actions/checkout@v4
- Times inside the .log files are UTC

## Jobs and steps

### tick: cancelled (25m 1s, runner: GitHub Actions 1000001501)
- ✅ Set up job (1s)
- 🚫 Run actions/checkout@v4 (24m 59s)
- ⏭️ Start the reels whose time has come (0s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- failure: The job has exceeded the maximum execution time of 25m0s
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- failure: The operation was canceled.

## Error lines (last 40)
~~~
01_tick.log:96: 02:40:56 ##[error]The operation was canceled.
~~~

## Around the failure in 01_tick

~~~
02:15:57   repository: hacker-sk/stickman-renderer
02:15:57   token: ***
02:15:57   ssh-strict: true
02:15:57   ssh-user: git
02:15:57   persist-credentials: true
02:15:57   clean: true
02:15:57   sparse-checkout-cone-mode: true
02:15:57   fetch-depth: 1
02:15:57   fetch-tags: false
02:15:57   show-progress: true
02:15:57   lfs: false
02:15:57   submodules: false
02:15:57   set-safe-directory: true
02:15:57   allow-unsafe-pr-checkout: false
02:15:57 env:
02:15:57   GH_TOKEN: ***
02:15:57 ##[endgroup]
02:15:57 Syncing repository: hacker-sk/stickman-renderer
02:15:57 ##[group]Getting Git version info
02:15:57 Working directory is '/home/runner/work/stickman-renderer/stickman-renderer'
02:15:57 [command]/usr/bin/git version
02:15:57 git version 2.56.1
02:15:57 ##[endgroup]
02:15:57 Temporarily overriding HOME='/home/runner/work/_temp/b6910e2c-d46c-452c-b422-97e62a1f3caa' before making global git config changes
02:15:57 Adding repository directory to the temporary git global config as a safe directory
02:15:57 [command]/usr/bin/git config --global --add safe.directory /home/runner/work/stickman-renderer/stickman-renderer
02:15:57 Deleting the contents of '/home/runner/work/stickman-renderer/stickman-renderer'
02:15:57 ##[group]Initializing the repository
02:15:57 [command]/usr/bin/git init /home/runner/work/stickman-renderer/stickman-renderer
02:15:57 hint: Using 'master' as the name for the initial branch. This default branch name
02:15:57 hint: will change to "main" in Git 3.0. To configure the initial branch name
02:15:57 hint: to use in all of your new repositories, which will suppress this warning,
02:15:57 hint: call:
02:15:57 hint:
02:15:57 hint: 	git config --global init.defaultBranch <name>
02:15:57 hint:
02:15:57 hint: Names commonly chosen instead of 'master' are 'main', 'trunk' and
02:15:57 hint: 'development'. The just-created branch can be renamed via this command:
02:15:57 hint:
02:15:57 hint: 	git branch -m <name>
02:15:57 hint:
02:15:57 hint: Disable this message with "git config set advice.defaultBranchName false"
02:15:57 Initialized empty Git repository in /home/runner/work/stickman-renderer/stickman-renderer/.git/
02:15:57 [command]/usr/bin/git remote add origin https://github.com/hacker-sk/stickman-renderer
02:15:57 ##[endgroup]
02:15:57 ##[group]Disabling automatic garbage collection
02:15:57 [command]/usr/bin/git config --local gc.auto 0
02:15:57 ##[endgroup]
02:15:57 ##[group]Setting up auth
02:15:57 [command]/usr/bin/git config --local --name-only --get-regexp core\.sshCommand
02:15:57 [command]/usr/bin/git submodule foreach --recursive sh -c "git config --local --name-only --get-regexp 'core\.sshCommand' && git config --local --unset-all 'core.sshCommand' || :"
02:15:57 [command]/usr/bin/git config --local --name-only --get-regexp http\.https\:\/\/github\.com\/\.extraheader
02:15:57 [command]/usr/bin/git submodule foreach --recursive sh -c "git config --local --name-only --get-regexp 'http\.https\:\/\/github\.com\/\.extraheader' && git config --local --unset-all 'http.https://github.com/.extraheader' || :"
02:15:57 [command]/usr/bin/git config --local --name-only --get-regexp ^includeIf\.gitdir:
02:15:57 [command]/usr/bin/git submodule foreach --recursive git config --local --show-origin --name-only --get-regexp remote.origin.url
02:15:57 [command]/usr/bin/git config --local http.https://github.com/.extraheader AUTHORIZATION: basic [HIDDEN]
02:15:57 ##[endgroup]
02:15:57 ##[group]Fetching the repository
02:15:57 [command]/usr/bin/git -c protocol.version=2 fetch --no-tags --prune --no-recurse-submodules --depth=1 origin +refs/heads/main*:refs/remotes/origin/main* +refs/tags/main*:refs/tags/main*
02:40:56 ##[error]The operation was canceled.
~~~
