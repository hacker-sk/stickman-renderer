#!/usr/bin/env python3
"""Copies each video run's debug artifacts (model replies, prompts, errors, pictures, GIFs) next to its logs:
<run folder>/files, listed in files.md, kept FILES_DAYS days. Usage: save_run_files.py <run-logs folder>
It is given no repository secrets (GitHub holds workflows that hand them all over), so keys are found by their shape."""
import io, json, os, re, subprocess, sys, tempfile, time
from datetime import datetime, timedelta
from pathlib import Path

# The log saver's helpers (api, clean, split_log), without running its main().
L = {"__name__": "lib"}
exec(Path(__file__).with_name("save_run_logs.py").read_text(encoding="utf-8").replace("\nmain()\n", "\n"), L)

FILES_DAYS = 7
TEXT_LIMIT, PICTURE_LIMIT = 20_000_000, 6_000_000   # bytes per run
# Login screenshots and account page data must not land in a public repo.
SKIP_ARTIFACT = re.compile(r"login|intake|session|cookie", re.I)
SKIP_FILE = re.compile(r"cookie|session|storage[-_]?state|credential|rclone|\.har$", re.I)
PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
BINARY = {".mp4", ".mov", ".webm", ".mkv", ".mp3", ".wav", ".m4a", ".ogg", ".aac", ".flac",
          ".ttf", ".otf", ".zip", ".gz", ".tar", ".npy", ".pt", ".onnx"}
# On top of clean() in save_run_logs.py.
SHAPES = [(re.compile(p), r) for p, r in [
    (r"(?i)((?:cookie|x-api-key|x-goog-api-key|api[-_]key)['\"]?\s*[:=]\s*['\"]?)[^'\"\n,}]+", r"\1[HIDDEN]"),
    (r"(?i)((?:access_token|refresh_token|id_token|client_secret|api_?token|x-auth-token|password|passwd)"
     r"\\?[\"']?\s*[:=]\s*\\?[\"']?)[^\\\"'\s,{}\[\]]{6,}", r"\1[HIDDEN]"),
    (r"https?://[\w.-]+\.(?:modal\.run|trycloudflare\.com|ngrok\.io|ngrok\.app|ngrok-free\.app|gradio\.live)\b",
     "[PRIVATE_URL]"),
    (r"GOCSPX-[\w-]{20,}", "[KEY]"),
    (r"(?<![0-9a-fA-F])[0-9a-f]{32}(?![0-9a-fA-F])", "[ID]"),   # account ids and hex keys (commit ids are 40)
]]


def random_word(match):
    """A long word that switches often between capitals, small letters and digits is treated as a key."""
    word = match.group()
    if not all(re.search(p, word) for p in ("[A-Z]", "[a-z]", "[0-9]")):
        return word
    kind = lambda c: 0 if c.isupper() else 1 if c.islower() else 2
    changes = sum(kind(a) != kind(b) for part in re.split("[-_]", word) for a, b in zip(part, part[1:]))
    return "[LONG_TOKEN]" if changes > 0.35 * len(word) else word


def hide(text):
    text = L["clean"](text)   # first, so known kinds of key keep their clearer label
    for pattern, repl in SHAPES:
        text = pattern.sub(repl, text)
    return re.sub(r"[A-Za-z0-9_-]{32,}", random_word, text)


def convert(path, rel):
    """(kind, name, bytes) for a file to keep, or the reason it is not copied."""
    ext, size = path.suffix.lower(), path.stat().st_size
    if SKIP_FILE.search(rel):
        return "may hold login data"
    if ext in BINARY:
        return "video, audio or binary"
    if size > 30_000_000:
        return "too big"
    data = path.read_bytes()
    if ext == ".gif":
        return ("picture", rel, data) if size <= 3_000_000 else "GIF over 3 MB"
    if ext in PICTURES:
        try:
            from PIL import Image
            image = Image.open(io.BytesIO(data)).convert("RGB")
            image.thumbnail((1000, 1000))
            out = io.BytesIO()
            image.save(out, "JPEG", quality=70)
        except Exception as e:
            return f"picture could not be read: {type(e).__name__}"
        return ("picture", rel if ext in (".jpg", ".jpeg") else rel + ".jpg", out.getvalue())
    if b"\0" in data[:4096]:
        return "binary"
    text = data.decode("utf-8", errors="replace")
    if '"cookies"' in text:
        return "may hold login data"
    if ext == ".json" and len(text) > L["PART"]:
        try:
            text = json.dumps(json.loads(text), indent=1, ensure_ascii=False)   # one huge line cannot be split
        except ValueError:
            pass
    return ("text", rel, hide(text).encode("utf-8"))


def copy_files(root, entry):
    """True when done, False to try again next time."""
    folder, rid = root / entry["folder"], entry["run_id"]
    run = L["api"](f"actions/runs/{rid}")
    if (run.get("head_repository") or {}).get("full_name") != L["REPO"]:
        return True   # never copy files made by a fork
    lines, done = [], True
    used, limit = {"text": 0, "picture": 0}, {"text": TEXT_LIMIT, "picture": PICTURE_LIMIT}
    artifacts = L["api"](f"actions/runs/{rid}/artifacts?per_page=100")["artifacts"]
    for a in sorted(artifacts, key=lambda a: ("debug" not in a["name"], a["name"])):
        name = a["name"]
        reason = ("expired on GitHub" if a.get("expired")
                  else "login or account data, not for a public repo" if SKIP_ARTIFACT.search(name)
                  else "too big" if a["size_in_bytes"] > 300_000_000 else "")
        if reason:
            lines.append(f"- artifact {name}: not copied ({reason})")
            continue
        with tempfile.TemporaryDirectory() as tmp:
            p = subprocess.run(["gh", "run", "download", str(rid), "-R", L["REPO"], "-n", name, "-D", tmp],
                               capture_output=True)
            if p.returncode:
                lines.append(f"- artifact {name}: download failed ({p.stderr.decode(errors='replace').strip()[:200]})")
                done = False
                continue
            for path in sorted(f for f in Path(tmp).rglob("*") if f.is_file() and not f.is_symlink()):
                rel = f"{name}/{path.relative_to(tmp).as_posix()}"
                result = convert(path, rel)
                if not isinstance(result, str) and used[result[0]] + len(result[2]) > limit[result[0]]:
                    result = "over this run's size limit"
                if isinstance(result, str):
                    lines.append(f"- {rel}: not copied ({result})")
                    continue
                kind, new, data = result
                used[kind] += len(data)
                target = folder / "files" / new
                target.parent.mkdir(parents=True, exist_ok=True)
                chunks = list(L["split_log"]("x", data.decode("utf-8")).values()) if kind == "text" else []
                if len(chunks) > 1:
                    for i, chunk in enumerate(chunks, 1):
                        target.with_name(f"{target.stem}.part{i:02d}{target.suffix}").write_text(chunk, encoding="utf-8")
                    lines.append(f"- files/{new} (in {len(chunks)} parts)")
                else:
                    target.write_bytes(data)
                    lines.append(f"- files/{new} ({len(data)} bytes)")
    if lines:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "files.md").write_text(
            f"# Debug files of run #{entry['n']:04d}\n\nCopied files are in files/ and are kept {FILES_DAYS} days.\n\n"
            + "\n".join(lines) + "\n", encoding="utf-8")
        summary = folder / "summary.md"
        if summary.exists() and "files.md" not in summary.read_text(encoding="utf-8"):
            with summary.open("a", encoding="utf-8") as f:
                f.write("\nDebug files: see files.md in this folder\n")
    return done


def prune(root, cutoff):
    """Drops debug files of runs older than the cutoff (logs and summaries stay)."""
    git = ["git", "-C", str(root)]
    names = subprocess.run(git + ["ls-files", "-z", "--", "runs"], capture_output=True, check=True).stdout.split(b"\0")
    old = [n for n in names
           if (m := re.match(rb"runs/[^/]+/\d{4}_(\d{4}-\d\d-\d\d)_[^/]+/files/", n)) and m[1].decode() < cutoff]
    if old:
        subprocess.run(git + ["update-index", "--force-remove", "-z", "--stdin"],
                       input=b"\0".join(old) + b"\0", check=True)
    return len(old)


def main():
    root = Path(sys.argv[1])
    index_file = root / "index.json"
    if not index_file.exists():
        return
    index = json.loads(index_file.read_text(encoding="utf-8"))
    cutoff = f"{datetime.now(L['IST']) - timedelta(days=FILES_DAYS):%Y-%m-%d}"
    begun, handled = time.time(), 0
    for entry in sorted(index, key=lambda e: e["started"], reverse=True):
        if (entry.get("check") or entry.get("files") or entry["started"][:10] < cutoff
                or entry.get("file_tries", 0) >= 5):
            continue
        if time.time() - begun > 900:
            break   # the rest is copied by the next run
        try:
            done = copy_files(root, entry)
        except Exception as e:
            print(f"::warning::Debug files of run {entry['run_id']} not copied: {e}")
            done = False
        if done:
            entry["files"] = True
        else:
            entry["file_tries"] = entry.get("file_tries", 0) + 1
        handled += 1
    if handled:
        index_file.write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Debug files: {handled} run(s) handled, {prune(root, cutoff)} old file(s) removed")


main()
