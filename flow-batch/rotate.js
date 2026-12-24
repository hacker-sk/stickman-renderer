#!/usr/bin/env node
// Drop-in for "node run_shorts_cloud.js": cuts a package into random batches, and for EVERY batch either shares its pictures between
// the two accounts of this run's pair or gives the whole batch to one while the other rests (accounts.js). run_shorts_cloud.js runs
// once per part; missing scenes go to the partner; everything is put back under the real scene numbers.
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

// part numbering (scene_01..) -> package numbering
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
  const p = A.pickPair(l, runId);
  const num = (v, d) => { const x = parseFloat(v); return Number.isFinite(x) ? x : d; };
  const random = String(process.env.FLOW_RANDOM_BATCH || "on").trim().toLowerCase() !== "off";
  const fixed = Math.max(1, Math.min(10, Math.round(num(process.env.SHORTS_CHUNK, 5))));
  const min = random ? Math.max(1, Math.min(10, Math.round(num(process.env.FLOW_BATCH_MIN, 2)))) : fixed;
  const max = random ? Math.max(min, Math.min(10, Math.round(num(process.env.FLOW_BATCH_MAX, 7)))) : fixed;
  const sizes = A.batchSizes(prompts.length, min, max);
  const entry = { at: new Date().toISOString(), runId, package: crypto.createHash("sha1").update(text).digest("hex").slice(0, 10), scenes: prompts.length, pair: p.pair, batches: [] };
  rm(MINE); fs.mkdirSync(MINE, { recursive: true });
  console.log("ROTATION: pair " + A.PAIRS[p.pair].join("+") + " (logged in: " + (p.ids.join(", ") || "none") + "), batches " + sizes.join(", "));

  const finish = () => {
    publish(KEEP); publish(FINAL);
    fs.writeFileSync(path.join(FINAL, "manifest.json"), JSON.stringify({ made: made().size, batches: entry.batches }, null, 1));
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

  const sleep = (sec) => new Promise((res) => setTimeout(res, sec * 1000));
  const left = () => budget - (Date.now() - started);
  const bench = {};          // blocked for "unusual activity": sits out the next batch only
  const dead = new Set();    // made nothing without a block (login or page problem): out for the rest of this run
  let code = 0, lastSolo = 0, start = 0, empty = 0;
  for (let b = 0; b < sizes.length; b++) {
    const batch = [...Array(sizes[b]).keys()].map((k) => start + k);
    start += sizes[b];
    const alive = p.ids.filter((id) => !dead.has(id));
    const fit = alive.filter((id) => !bench[id]);
    const ids = fit.length ? fit : alive;
    for (const id of Object.keys(bench)) if (--bench[id] <= 0) delete bench[id];
    if (!ids.length || left() < 12 * 60000) { console.log("::warning::ROTATION: " + (ids.length ? "no time left" : "no working account") + ", other providers make the rest"); break; }
    if (b > 0) {
      const lo = num(process.env.SHORTS_PAUSE_MIN, 2), hi = Math.max(lo, num(process.env.SHORTS_PAUSE_MAX, 6));
      const wait = Math.min((lo + Math.random() * (hi - lo)) * 60, Math.max(0, left() / 1000 - 12 * 60));
      console.log("ROTATION: pause " + Math.round(wait / 6) / 10 + " min before the next batch");
      await sleep(wait);
    }
    const queue = A.splitBatch(batch, ids, l.load, lastSolo, { mode: process.env.FLOW_ROTATE_MODE });
    lastSolo = queue.length === 1 ? queue[0].id : 0;
    const how = queue.length === 1 ? "whole batch to one account" : "shared";
    const rec = { batch: b + 1, size: batch.length, how, parts: [] };
    entry.batches.push(rec);
    console.log("ROTATION: batch " + (b + 1) + "/" + sizes.length + " " + how + " -> " + queue.map((q) => "account " + q.id + ": scenes " + q.idx.map((i) => i + 1).join(",")).join(" | "));
    const before = made().size;
    for (let n = 0; n < queue.length; n++) {
      const part = queue[n];
      const idx = part.idx.filter((i) => !made().has(i));
      if (!idx.length || left() < 12 * 60000) continue;
      if (n > 0) await sleep(num(process.env.FLOW_DELAY_MIN, 45));
      A.use(part.id);
      rm(KEEP_ROOT); rm(FINAL);
      fs.writeFileSync(path.join(ROOT, LEG_FILE), JSON.stringify(idx.map((i) => prompts[i]), null, 1));
      // one part = exactly one batch inside run_shorts_cloud.js
      code = await runLeg(Object.assign({}, process.env, { PROMPTS_FILE: LEG_FILE, SHORTS_DRIVE_SUB: "", FLOW_RANDOM_BATCH: "off", SHORTS_CHUNK: "10", SHORTS_BUDGET_MIN: String(Math.floor(left() / 60000)) }), idx, sub);
      let inner = [];
      try { inner = JSON.parse(fs.readFileSync(path.join(FINAL, "manifest.json"), "utf8")).batches || []; } catch (e) {}
      const blocked = inner.some((x) => x.blocked);
      const got = idx.filter((i) => made().has(i)).length;
      l.load[part.id] = (l.load[part.id] || 0) + got;
      if (blocked) bench[part.id] = 1;
      else if (!got) dead.add(part.id);
      rec.parts.push({ account: part.id, asked: idx.length, made: got, blocked, exit: code, recovery: !!part.recovery });
      upload(sub);
      // recovery: what this account did not make goes to the partner (once)
      const missing = idx.filter((i) => !made().has(i));
      const partner = ids.find((id) => id !== part.id && !dead.has(id) && !bench[id]);
      if (missing.length && partner && !part.recovery) queue.push({ id: partner, idx: missing, recovery: true });
    }
    empty = made().size === before ? empty + 1 : 0;
    if (empty >= 2) { console.log("::warning::ROTATION: 2 batches in a row made nothing, stopping"); break; }
  }
  finish();
  if (uploading) await new Promise((r) => uploading.on("close", r));
  upload(sub);
  console.log("ROTATION: " + entry.made + " of " + prompts.length + " pictures made");
  const none = entry.made < prompts.length && !entry.batches.length;
  if (none && process.env.GITHUB_OUTPUT) fs.appendFileSync(process.env.GITHUB_OUTPUT, "flow_aborted=true\nflow_abort_reason=no Flow account available\n");
  process.exitCode = none ? 3 : (entry.made === prompts.length ? 0 : code);
}

main().catch((e) => { console.log("::error::ROTATION: " + ((e && e.stack) || e)); try { A.use(1); } catch (x) {} process.exit(1); });
