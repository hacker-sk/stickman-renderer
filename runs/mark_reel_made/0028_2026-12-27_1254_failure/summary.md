# Run #0028: Mark reel made: FAILURE

- Title: New reel: sheep, dog and fox, emotional value trap (Flow Cloud, story…
- Trigger: push (event push, by hacker-sk)
- Started: 27 Dec 2026 12:54 IST, took 15s
- Branch / commit: main / 3316104
- GitHub: https://github.com/hacker-sk/stickman-renderer/actions/runs/52074732648 (run number 1, attempt 1)
- Failed step: Mark the queue script as made
- Times inside the .log files are UTC

## Jobs and steps

### mark: failure (12s, runner: GitHub Actions 1000001265)
- ✅ Set up job (1s)
- ✅ Run actions/checkout@v4 (5s)
- ❌ Mark the queue script as made (3s)
- ✅ Post Run actions/checkout@v4 (0s)
- ✅ Complete job (0s)
- warning: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/
- failure: Process completed with exit code 1.

## Error lines (last 40)
~~~
01_mark.log:176: 07:24:27 ##[error]Process completed with exit code 1.
~~~

## Around the failure in 01_mark

~~~
07:24:24 Updating files:  75% (275/366)
07:24:24 Updating files:  76% (279/366)
07:24:24 Updating files:  77% (282/366)
07:24:24 Updating files:  78% (286/366)
07:24:24 Updating files:  79% (290/366)
07:24:24 Updating files:  80% (293/366)
07:24:24 Updating files:  81% (297/366)
07:24:24 Updating files:  82% (301/366)
07:24:24 Updating files:  83% (304/366)
07:24:24 Updating files:  84% (308/366)
07:24:24 Updating files:  85% (312/366)
07:24:24 Updating files:  86% (315/366)
07:24:24 Updating files:  87% (319/366)
07:24:24 Updating files:  88% (323/366)
07:24:24 Updating files:  89% (326/366)
07:24:24 Updating files:  90% (330/366)
07:24:24 Updating files:  91% (334/366)
07:24:24 Updating files:  92% (337/366)
07:24:24 Updating files:  93% (341/366)
07:24:24 Updating files:  94% (345/366)
07:24:24 Updating files:  95% (348/366)
07:24:24 Updating files:  96% (352/366)
07:24:24 Updating files:  97% (356/366)
07:24:24 Updating files:  98% (359/366)
07:24:24 Updating files:  99% (363/366)
07:24:24 Updating files: 100% (366/366)
07:24:24 Updating files: 100% (366/366), done.
07:24:24 Switched to a new branch 'main'
07:24:24 branch 'main' set up to track 'origin/main'.
07:24:24 ##[endgroup]
07:24:24 [command]/usr/bin/git log -1 --format=%H
07:24:24 3316104bf82f30b9f5bb2ae2edceed8f4ebc27f1
07:24:24 ##[group]Run python3 - <<'EOF'
07:24:24 python3 - <<'EOF'
07:24:24 import json, re, pathlib
07:24:24 qid = str(json.load(open("jobs/package.json", encoding="utf-8")).get("queue_id") or "")
07:24:24 path = pathlib.Path("reels/queue") / (qid + ".json")
07:24:24 if not re.fullmatch(r"[A-Za-z0-9-]{8,80}", qid) or not path.exists():
07:24:24     print("No queue script for this package:", qid or "(no queue_id)")
07:24:24 else:
07:24:24     old = path.read_text(encoding="utf-8")
07:24:24     path.write_text(old.replace('"status": "pending"', '"status": "made"', 1), encoding="utf-8")
07:24:24 EOF
07:24:24 if git diff --quiet; then exit 0; fi
07:24:24 git config user.name "github-actions[bot]"
07:24:24 git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
07:24:24 git commit -am "reel queue: mark script as made [skip ci]"
07:24:24 git pull --rebase origin "main"
07:24:24 git push
07:24:24 shell: /usr/bin/bash -e {0}
07:24:24 ##[endgroup]
07:24:25 [main ce43c7c] reel queue: mark script as made [skip ci]
07:24:25  1 file changed, 1 insertion(+), 1 deletion(-)
07:24:26 From https://github.com/hacker-sk/stickman-renderer
07:24:26  * branch            main       -> FETCH_HEAD
07:24:26 Current branch main is up to date.
07:24:27 To https://github.com/hacker-sk/stickman-renderer
07:24:27  ! [remote rejected] main -> main (cannot lock ref 'refs/heads/main': is at 27718b869fa1f652b63979b80bfeb83f7ab49521 but expected 3316104bf82f30b9f5bb2ae2edceed8f4ebc27f1)
07:24:27 error: failed to push some refs to 'https://github.com/hacker-sk/stickman-renderer'
07:24:27 ##[error]Process completed with exit code 1.
~~~
