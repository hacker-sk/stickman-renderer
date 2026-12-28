#!/usr/bin/env python3
"""Saves finished workflow runs (details + logs) into a checkout of the run-logs branch.
Usage: save_run_logs.py <folder>. Needs gh with GH_TOKEN. Runs already saved are skipped."""
import json, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = os.environ["GITHUB_REPOSITORY"]
SELF = ".github/workflows/save_run_logs.yml"
IST = timezone(timedelta(hours=5, minutes=30))
PART = 100_000   # longer logs are split into parts of about this many characters; nothing is cut
ICON = {"success": "✅", "failure": "❌", "skipped": "⏭️", "cancelled": "🚫"}
ERROR = re.compile(r"##\[error\]|Traceback \(most recent|\b\w*(?:Error|Exception):|\bfatal:|❌")

# The repo is public: hide anything that looks like a credential or personal detail.
HIDE = [(re.compile(p), r) for p, r in [
    (r"AIza[\w-]{30,}|\bAQ\.[\w-]{30,}|\b(?:sk|gsk|nvapi|hf|tskey|csk)[-_][\w-]{20,}", "[KEY]"),
    (r"\bgh[pousr]_\w{20,}|\bgithub_pat_\w{20,}|\bya29\.[\w-]+|1//[\w-]{30,}", "[TOKEN]"),
    (r"\beyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{10,}", "[TOKEN]"),
    (r"\d{8,10}:[\w-]{35}", "[BOT_TOKEN]"),
    (r"(?i)([?&](?:key|api_?key|token|access_token|sig|signature|x-amz-signature|x-goog-signature)=)[^&\s\"']+", r"\1[HIDDEN]"),
    (r"(?i)(authorization['\"]?\s*[:=]\s*['\"]?(?:bearer |basic |token )?)[^\s'\"]+", r"\1[HIDDEN]"),
    (r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}\b", "[EMAIL]"),
    (r"(?i)([\\/]Users[\\/])[^\\/\s\"']+", r"\1[USER]"),
]]


def api(path, raw=False):
    p = subprocess.run(["gh", "api", f"repos/{REPO}/{path}"], capture_output=True)
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors="replace").strip()[:300])
    text = p.stdout.decode("utf-8", errors="replace")
    return text if raw else json.loads(text)


def clean(text):
    for pattern, repl in HIDE:
        text = pattern.sub(repl, text)
    return text


def when(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(IST)


def took(a, b):
    if not a or not b:
        return "-"
    s = max(int((when(b) - when(a)).total_seconds()), 0)
    return f"{s // 60}m {s % 60}s" if s >= 60 else f"{s}s"


def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()[:50] or "job"


def key(run):
    return f"{run['id']}-{run.get('run_attempt', 1)}"


def tidy_log(text):
    text = re.sub(r"\r+\n", "\n", text.lstrip("\ufeff"))
    text = re.sub(r"(?m)^(\d{4}-\d\d-\d\dT\S+ )?.*\r(?=[^\r\n])", r"\1", text)  # progress bars
    text = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", text)
    text = re.sub(r"(?m)^\d{4}-\d\d-\d\dT(\d\d:\d\d:\d\d)\.\d+Z ", r"\1 ", text)
    text = clean(text)
    return text


def split_log(name, text):
    """Splits at line ends, so every line is kept and each file stays small enough to read."""
    parts, size = [[]], 0
    for line in text.splitlines(keepends=True):
        if parts[-1] and size + len(line) > PART:
            parts.append([])
            size = 0
        parts[-1].append(line)
        size += len(line)
    if len(parts) == 1:
        return {f"{name}.log": text}
    return {f"{name}.part{i:02d}.log": "".join(p) for i, p in enumerate(parts, 1)}


def save_run(root, run, number):
    rid, attempt = run["id"], run.get("run_attempt", 1)
    stem = Path(run["path"].split("@")[0]).stem
    started = run.get("run_started_at") or run["created_at"]
    result = run.get("conclusion") or "unknown"
    actor = (run.get("triggering_actor") or {}).get("login", "-")
    trigger = {"schedule": "scheduled", "workflow_dispatch": "manual"}.get(run["event"], run["event"])
    if trigger == "manual" and actor.endswith("[bot]"):
        trigger = "started by a workflow"
    folder = f"runs/{stem}/{number:04d}_{when(started):%Y-%m-%d_%H%M}_{result}"

    jobs = api(f"actions/runs/{rid}/attempts/{attempt}/jobs?per_page=100")["jobs"]
    files, body, errors, tails, failed = {}, [], [], [], []
    for i, job in enumerate(jobs, 1):
        state = job.get("conclusion") or job.get("status")
        body.append(f"\n### {job['name']}: {state} ({took(job.get('started_at'), job.get('completed_at'))}, "
                    f"runner: {job.get('runner_name') or '-'})")
        for s in job.get("steps") or []:
            body.append(f"- {ICON.get(s.get('conclusion'), '•')} {s['name']} "
                        f"({took(s.get('started_at'), s.get('completed_at'))})")
            if s.get("conclusion") in ("failure", "timed_out", "cancelled"):
                failed.append(s["name"])
        try:
            for a in api(f"check-runs/{job['id']}/annotations?per_page=50"):
                body.append(f"- {a.get('annotation_level')}: {(a.get('message') or '')[:500]}")
        except RuntimeError:
            pass
        if state == "skipped":
            continue
        name = f"{i:02d}_{slug(job['name'])}"
        try:
            log = tidy_log(api(f"actions/jobs/{job['id']}/logs", raw=True))
        except RuntimeError as e:
            if "404" not in str(e) and "410" not in str(e):
                raise   # temporary problem: the whole run is tried again next time
            body.append(f"- log not available: {e}")
            continue
        parts = split_log(name, log)
        files.update(parts)
        for part_name, chunk in parts.items():
            errors += [f"{part_name}:{n}: {line[:300]}" for n, line in enumerate(chunk.split("\n"), 1)
                       if ERROR.search(line)]
        lines = log.split("\n")
        if state != "success":
            end = max((n for n, line in enumerate(lines) if "##[error]" in line), default=len(lines) - 1) + 1
            tails += [f"\n## Around the failure in {name}\n", "~~~"]
            tails += [line[:300] for line in lines[max(0, end - 60):end]] + ["~~~"]

    try:
        artifacts = [f"- {a['name']} ({a['size_in_bytes']} bytes)"
                     for a in api(f"actions/runs/{rid}/artifacts?per_page=100")["artifacts"]]
    except RuntimeError:
        artifacts = []

    summary = [
        f"# Run #{number:04d}: {run['name']}: {result.upper()}", "",
        f"- Title: {run.get('display_title', '')}",
        f"- Trigger: {trigger} (event {run['event']}, by {actor})",
        f"- Started: {when(started):%d %b %Y %H:%M} IST, took {took(started, run.get('updated_at'))}",
        f"- Branch / commit: {run.get('head_branch')} / {(run.get('head_sha') or '')[:7]}",
        f"- GitHub: {run.get('html_url')} (run number {run.get('run_number')}, attempt {attempt})",
        f"- Failed step: {', '.join(failed) or 'none'}",
        "- Times inside the .log files are UTC",
        "\n## Jobs and steps", *body,
    ]
    if artifacts:
        summary += ["\n## Artifacts", *artifacts]
    if errors:
        summary += ["\n## Error lines (last 40)", "~~~", *errors[-40:], "~~~"]
    summary += tails

    out = root / folder
    out.mkdir(parents=True, exist_ok=True)
    for name, log in files.items():
        (out / name).write_text(log, encoding="utf-8")
    (out / "summary.md").write_text(clean("\n".join(summary)) + "\n", encoding="utf-8")
    return {"n": number, "key": key(run), "run_id": rid, "started": f"{when(started):%Y-%m-%d %H:%M}",
            "workflow": run["name"], "title": clean(run.get("display_title", "")), "trigger": trigger,
            "result": result, "failed_step": ", ".join(failed), "folder": folder}


def write_index(root, index):
    cell = lambda v: str(v).replace("|", "/").replace("\n", " ")[:70]
    rows = ["# Run logs", "", "Newest first. In a run's folder read summary.md first; full logs are the .log files.", "",
            "| # | Started (IST) | Workflow | Title | Trigger | Result | Failed step | Folder |",
            "|---|---|---|---|---|---|---|---|"]
    for e in sorted(index, key=lambda e: e["n"], reverse=True):
        rows.append(f"| {e['n']:04d} | {e['started']} | {cell(e['workflow'])} | {cell(e['title'])} | {e['trigger']} "
                    f"| {ICON.get(e['result'], '')} {e['result']} | {cell(e['failed_step']) or '-'} | {e['folder']} |")
    (root / "INDEX.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    (root / "index.json").write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding="utf-8")


def main():
    root = Path(sys.argv[1])
    root.mkdir(parents=True, exist_ok=True)
    index_file = root / "index.json"
    index = json.loads(index_file.read_text(encoding="utf-8")) if index_file.exists() else []
    saved = {e["key"] for e in index}
    runs = api("actions/runs?status=completed&per_page=100")["workflow_runs"]
    new = [r for r in runs if r["path"].split("@")[0] != SELF and key(r) not in saved]
    number = max((e["n"] for e in index), default=0)
    for run in sorted(new, key=lambda r: r["updated_at"]):
        try:
            index.append(save_run(root, run, number + 1))
            number += 1
        except Exception as e:
            print(f"::warning::Run {run['id']} not saved, will retry next time: {e}")
    if new:
        write_index(root, index)
    print(f"{len(new)} new run(s), {len(index)} saved in total")


main()
