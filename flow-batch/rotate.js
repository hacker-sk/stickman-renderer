#!/usr/bin/env node
// Drop-in for "node run_shorts_cloud.js": shares the pictures of a package between Flow accounts (accounts.js), runs
// run_shorts_cloud.js once per account, hands missing scenes to the partner, and puts everything back under the real scene numbers.
// FLOW_ROTATE=off or a non-Camoufox browser = plain run_shorts_cloud.js. FLOW_ROTATE_MODE=auto|solo|split.
"use strict";
const fs = require("fs");
const path = require("path");
const cp = require("child_process");
const crypto = require("crypto");
const A = require("./accounts");

const ROOT = __dirname;
const SCENE = /^scene_(\d+)\.(png|jpe?g|webp)$/i;
const KEEP_ROOT = path.join(ROOT, "shorts_keep");
const KEEP = path.join(KEEP_ROOT, "final");
const MINE = path.join(ROOT, "rotate_keep");
const FINAL = path.join(ROOT, "downloads", "final");
const LEG_FILE = "prompts/shorts_flow_leg.json";
const pad = (n) => String(n).padStart(2, "0");
const rm = (p) => fs.rmSync(p, { recursive: true, force: true });
const ls = (d) => { try { return fs.readdirSync(d).filter((f) => SCENE.test(f)); } catch (e) { return []; } };
const sceneNo = (f) => parseInt(SCENE.exec(f)[1], 10);
const made = () => new Set(ls(MINE).map((f) => sceneNo(f) - 1));

// leg numbering (scene_01..) -> package numbering
function collect(idx) {
  for (const f of ls(KEEP)) {
    const g = idx[sceneNo(f) - 1];
    if (g === undefined || made().has(g)) continue;
    const src = path.join(KEEP, f);
    if (fs.statSync(src).size < 3000) continue;
    fs.copyFileSync(src, path.join(MINE, "scene_" + pad(g + 1) + "." + SCENE.exec(f)[2].toLowerCase()));
  }
}

function publish(dir) {
  fs.mkdirSync(dir, { recursive: true });
  for (const f of ls(dir)) rm(path.join(dir, f));
  for (const f of ls(MINE)) fs.copyFileSync(path.join(MINE, f), path.join(dir, f));
}

let uploading = null;
function upload(sub) {
  if (!sub || !(process.env.RCLONE_CONF || "").trim() || uploading || !ls(MINE).length) return;
  uploading = cp.spawn(process.execPath, ["drive_upload.js", sub], { cwd: ROOT, stdio: "inherit", env: Object.assign({}, process.env, { UPLOAD_QUICK: "1", UPLOAD_SRC: MINE, GITHUB_OUTPUT: "" }) });
  uploading.on("close", () => { uploading = null; });
  uploading.on("error", () => { uploading = null; });
}

let child = null;
function runLeg(env, idx, sub) {
  return new Promise((resolve) => {
    let n = 0;
    child = cp.spawn(process.execPath, ["run_shorts_cloud.js"], { cwd: ROOT, stdio: "inherit", env });
    const t = setInterval(() => { collect(idx); if (++n % 9 === 0) upload(sub); }, 5000);
    const end = (code) => { clearInterval(t); child = null; collect(idx); resolve(code); };
    child.on("exit", end);
    child.on("error", () => end(1));
  });
}

async function main() {
  const file = path.join(ROOT, process.env.PROMPTS_FILE || "prompts/shorts_flow.json");
  const browser = String(process.env.FLOW_BROWSER || "").toLowerCase();
  if (process.env.FLOW_ROTATE === "off" || browser !== "camoufox") {
    const r = cp.spawnSync(process.execPath, ["run_shorts_cloud.js"], { cwd: ROOT, stdio: "inherit", env: process.env });
    process.exit(r.status === null ? 1 : r.status);
  }
  const text = fs.readFileSync(file, "utf8");
  const prompts = JSON.parse(text);
  const runId = process.env.GITHUB_RUN_ID || String(Date.now());
  const sub = (process.env.SHORTS_DRIVE_SUB || "").trim();
  const budget = (parseFloat(process.env.SHORTS_BUDGET_MIN) || 205) * 60000;
  const started = Date.now();
  const l = A.ledger();
  const p = A.plan(l, runId, prompts.length, { mode: process.env.FLOW_ROTATE_MODE });
  const queue = A.shares(p, prompts.length);
  const entry = { at: new Date().toISOString(), runId, package: crypto.createHash("sha1").update(text).digest("hex").slice(0, 10), scenes: prompts.length, pair: p.pair, mode: p.mode, legs: [] };
  rm(MINE); fs.mkdirSync(MINE, { recursive: true });
  console.log("ROTATION: pair " + A.PAIRS[p.pair].join("+") + ", " + p.mode + " -> " + (queue.map((q) => "account " + q.id + ": " + q.idx.length).join(", ") || "no account available"));

  const finish = () => {
    publish(KEEP); publish(FINAL);
    fs.writeFileSync(path.join(FINAL, "manifest.json"), JSON.stringify({ made: made().size, legs: entry.legs }, null, 1));
    entry.made = made().size;
    entry.missing = prompts.map((_, i) => i + 1).filter((n) => !made().has(n - 1));
    l.runs.push(entry); A.save(l);
    fs.mkdirSync(path.join(ROOT, "long_debug"), { recursive: true });
    fs.writeFileSync(path.join(ROOT, "long_debug", "rotation_ledger.json"), JSON.stringify(l, null, 1));
    A.use(1); // other workflows (long video, login) find account 1 as before
  };
  for (const s of ["SIGINT", "SIGTERM"]) process.once(s, () => {
    if (child) { try { child.kill(s); } catch (e) {} }
    setTimeout(() => { finish(); process.exit(1); }, 4000);
  });

  let code = 0;
  while (queue.length) {
    const leg = queue.shift();
    const idx = leg.idx.filter((i) => !made().has(i));
    const left = budget - (Date.now() - started);
    if (!idx.length) continue;
    if (left < 12 * 60000) { console.log("::warning::ROTATION: no time left, other providers make the rest"); break; }
    const waiting = queue.reduce((a, q) => a + q.idx.length, 0);
    A.use(leg.id);
    rm(KEEP_ROOT); rm(FINAL);
    fs.writeFileSync(path.join(ROOT, LEG_FILE), JSON.stringify(idx.map((i) => prompts[i]), null, 1));
    console.log("ROTATION: account " + leg.id + " makes scenes " + idx.map((i) => i + 1).join(","));
    code = await runLeg(Object.assign({}, process.env, { PROMPTS_FILE: LEG_FILE, SHORTS_DRIVE_SUB: "", SHORTS_BUDGET_MIN: String(Math.floor(left * idx.length / (idx.length + waiting) / 60000)) }), idx, sub);
    let batches = [];
    try { batches = JSON.parse(fs.readFileSync(path.join(FINAL, "manifest.json"), "utf8")).batches || []; } catch (e) {}
    const lastBatch = batches[batches.length - 1];
    const blocked = !!(lastBatch && lastBatch.blocked && !lastBatch.made);
    const got = idx.filter((i) => made().has(i)).length;
    l.load[leg.id] = (l.load[leg.id] || 0) + got;
    if (blocked) l.restUntil[leg.id] = Date.now() + A.REST_MS;
    entry.legs.push({ account: leg.id, asked: idx.length, made: got, blocked, exit: code, recovery: !!leg.recovery });
    upload(sub);
    // recovery: what this account did not make goes to the partner (once)
    const missing = idx.filter((i) => !made().has(i));
    const partner = p.ids.find((id) => id !== leg.id && !(l.restUntil[id] > Date.now()));
    if (missing.length && partner && !leg.recovery) {
      const q = queue.find((x) => x.id === partner);
      if (q) q.idx = q.idx.concat(missing);
      else queue.push({ id: partner, idx: missing, recovery: true });
    }
  }
  finish();
  if (uploading) await new Promise((r) => uploading.on("close", r));
  upload(sub);
  console.log("ROTATION: " + entry.made + " of " + prompts.length + " pictures made");
  const none = entry.made < prompts.length && !entry.legs.length;
  if (none && process.env.GITHUB_OUTPUT) fs.appendFileSync(process.env.GITHUB_OUTPUT, "flow_aborted=true\nflow_abort_reason=no Flow account available\n");
  process.exitCode = none ? 3 : (entry.made === prompts.length ? 0 : code);
}

main().catch((e) => { console.log("::error::ROTATION: " + ((e && e.stack) || e)); try { A.use(1); } catch (x) {} process.exit(1); });
