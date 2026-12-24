#!/usr/bin/env node
// Drop-in for "node run_shorts_cloud.js": random batches, each shared between this run's two accounts or given to one while the other
// rests (accounts.js). Each account has its OWN folder (slots/<n>: code copy, session, block count) and its OWN Camoufox browser, opened at
// its first turn and kept for the whole pass. A blocked account waits OUTSIDE the batch (4-8 min, or 15-25 min after 3 in a row) while the
// other one goes on generating; missing scenes go back to the front of the list. Pass 2 is a new process, so everything loads fresh.
// FLOW_ROTATE=off or a non-Camoufox browser = plain run_shorts_cloud.js. FLOW_ROTATE_MODE=auto|solo|split.
"use strict";
const fs = require("fs");
const path = require("path");
const cp = require("child_process");
const crypto = require("crypto");
const A = require("./accounts");

const ROOT = __dirname;
const SCENE = /^scene_(\d+)\.(png|jpe?g|webp)$/i;
const KEEP = path.join(ROOT, "shorts_keep", "final");
const MINE = path.join(ROOT, "rotate_keep");
const FINAL = path.join(ROOT, "downloads", "final");
const PART = "prompts/shorts_flow_part.json";
const env0 = process.env;
const num = (v, d) => { const x = parseFloat(v); return Number.isFinite(x) ? x : d; };
const between = (lo, hi) => lo + Math.random() * Math.max(0, hi - lo);
const dflt = (k, v) => { if (!String(env0[k] || "").trim()) env0[k] = String(v); };
const pad = (n) => String(n).padStart(2, "0");
const rm = (p) => fs.rmSync(p, { recursive: true, force: true });
const ls = (d) => { try { return fs.readdirSync(d).filter((f) => SCENE.test(f)); } catch (e) { return []; } };
const sceneNo = (f) => parseInt(SCENE.exec(f)[1], 10);
const made = () => new Set(ls(MINE).map((f) => sceneNo(f) - 1));
const sleep = (sec) => new Promise((r) => setTimeout(r, sec * 1000));
const warn = (m) => console.log("::warning::ROTATION: " + m);
const owner = {}; // scene index -> which account and batch made its picture
const nums = (list) => list.map((i) => i + 1).join(",") || "none";

// same defaults as run_shorts_cloud.js
function defaults() {
  env0.FLOW_ENGINE = "direct";
  env0.FLOW_BLOCK_MODE = "cooldown";
  env0.FLOW_LAUNCH = "live";
  dflt("FLOW_TYPE_MODE", "type"); dflt("FLOW_PROMPT_WAIT_SECONDS", 420); dflt("FLOW_BLOCK_WAITS", "4-8");
  dflt("FLOW_DELAY_MIN", 45); dflt("FLOW_DELAY_MAX", 90); dflt("FLOW_PAUSE_BROWSE", "on");
  try {
    const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, "config.json"), "utf8"));
    if (env0.FLOW_MODEL && !require("./flow_utils").validateModel(env0.FLOW_MODEL, cfg.allowedModels).ok) env0.FLOW_MODEL = "Nano Banana 2.1";
    if (env0.FLOW_ASPECT && !require("./flow_helpers").resolveAspect(env0.FLOW_ASPECT)) env0.FLOW_ASPECT = "3:4";
  } catch (e) { warn("model / aspect check skipped: " + String(e.message).slice(0, 100)); }
}

async function online() {
  if (env0.ROTATE_ASSUME_ONLINE === "1") return true;
  for (const u of ["https://api.github.com/", "https://flow.google.com/"]) {
    try { await fetch(u, { method: "HEAD", signal: AbortSignal.timeout(8000) }); } catch (e) { return false; }
  }
  return true;
}

// ---- one account: folder + browser ----
function openSlot(id, promptsText) {
  const dir = path.join(ROOT, "slots", String(id));
  fs.mkdirSync(path.join(dir, "prompts"), { recursive: true });
  for (const f of fs.readdirSync(ROOT, { withFileTypes: true })) if (f.isFile()) fs.copyFileSync(path.join(ROOT, f.name), path.join(dir, f.name));
  fs.writeFileSync(path.join(dir, "prompts", "shorts_flow.json"), promptsText); // the Library key of the package (package_key.js)
  A.checkout(id, path.join(dir, "session"));
  return { id, dir, port: 9444 + id, host: null, reuse: false, batches: 0, coolUntil: 0, fails: 0, dead: false, blocks: require(path.join(dir, "block_state.js")) };
}
const hostEnv = (s, extra) => Object.assign({}, env0, { CAMOUFOX_HOST_PORT: String(s.port) }, extra);

async function startHost(s) {
  if (s.host && s.host.exitCode === null) return true;
  const state = path.join(s.dir, "long_debug", "camoufox_host.json");
  const failed = path.join(s.dir, "long_debug", "camoufox_host.failed");
  rm(state); rm(failed);
  console.log("ROTATION: account " + s.id + ": opening its browser");
  s.host = cp.spawn(process.execPath, ["-r", "./direct_wait_fix.js", "camoufox_host.js"], { cwd: s.dir, stdio: "inherit", env: hostEnv(s) });
  s.reuse = false;
  for (let i = 0; i < 360; i++) {
    if (fs.existsSync(state)) return true;
    if (fs.existsSync(failed) || s.host.exitCode !== null) break;
    await sleep(0.5);
  }
  s.host.kill("SIGKILL"); s.host = null;
  return false;
}

function hostCommand(s, args, env, limitMs) {
  return new Promise((resolve) => {
    const c = cp.spawn(process.execPath, ["camoufox_host.js"].concat(args), { cwd: s.dir, stdio: "inherit", env: hostEnv(s, env) });
    let timedOut = false;
    const t = setTimeout(() => { timedOut = true; c.kill("SIGKILL"); }, limitMs);
    const end = (code) => { clearTimeout(t); resolve({ code, timedOut }); };
    c.on("exit", end); c.on("error", () => end(1));
  });
}

async function closeSlot(s) {
  if (s.host && s.host.exitCode === null) {
    await hostCommand(s, ["stop"], {}, 90000); // saves the cookies, closes the browser
    s.host.kill("SIGKILL");
  }
  s.host = null;
  A.checkin(s.id, path.join(s.dir, "session"));
}

// part numbering (scene_01..) -> package numbering
function collect(dir, idx, who) {
  const from = path.join(dir, "downloads", "final");
  for (const f of ls(from)) {
    const g = idx[sceneNo(f) - 1];
    if (g === undefined || made().has(g)) continue;
    const src = path.join(from, f);
    if (fs.statSync(src).size < 3000) continue;
    fs.copyFileSync(src, path.join(MINE, "scene_" + pad(g + 1) + "." + SCENE.exec(f)[2].toLowerCase()));
    owner[g] = who;
    console.log("FLOW ACCOUNT " + who.account + ": picture for scene " + (g + 1) + " saved (batch " + who.batch + ")");
  }
}

function publish(to) {
  fs.mkdirSync(to, { recursive: true });
  for (const f of ls(to)) rm(path.join(to, f));
  for (const f of ls(MINE)) fs.copyFileSync(path.join(MINE, f), path.join(to, f));
}

let uploading = null;
function upload(sub) {
  if (!sub || !(env0.RCLONE_CONF || "").trim() || uploading || !ls(MINE).length) return;
  uploading = cp.spawn(process.execPath, ["drive_upload.js", sub], { cwd: ROOT, stdio: "inherit", env: Object.assign({}, env0, { UPLOAD_QUICK: "1", UPLOAD_SRC: MINE, GITHUB_OUTPUT: "" }) });
  uploading.on("close", () => { uploading = null; });
  uploading.on("error", () => { uploading = null; });
}

// One part (the account's share of a batch) in the account's open browser.
async function runPart(s, idx, prompts, minutesLeft, sub) {
  rm(path.join(s.dir, "downloads")); rm(path.join(s.dir, "debug"));
  const home = env0.HOME ? path.resolve(env0.HOME, "Downloads") : "";
  if (home.startsWith(path.join(ROOT, "home"))) rm(home);
  fs.writeFileSync(path.join(s.dir, PART), JSON.stringify(idx.map((i) => prompts[i]), null, 1));
  // typing is slow (about 0.16 s per character): time limit from the real prompts
  const need = Math.ceil(idx.reduce((a, i) => a + String((prompts[i] && prompts[i].prompt) || prompts[i]).length * 0.16 + 150 + num(env0.FLOW_DELAY_MAX, 90), 0) / 60) + 25;
  const limit = Math.max(8, Math.min(Math.max(need, num(env0.SHORTS_BATCH_LIMIT_MIN, 60)) + (s.batches ? 0 : 10), minutesLeft - 8));
  if (!(await startHost(s))) return { code: 1, timedOut: false };
  const started = Date.now();
  const env = {
    PROMPTS_FILE: PART, FLOW_STEP_LIMIT_MIN: String(limit), FLOW_MAX_WAIT_MIN: String(limit),
    FLOW_KEEP_FLOW_TAB: "1", FLOW_REUSE_FLOW_TAB: s.reuse ? "1" : "0", FLOW_HISTORY: s.reuse ? "off" : (env0.FLOW_HISTORY || ""),
    FLOW_COOLDOWN_IMAGES: s.batches ? "0" : (env0.FLOW_COOLDOWN_IMAGES || ""),
    // a block ends the turn at once (block_state.js): the account waits OUTSIDE the batch while the partner generates
    FLOW_BLOCK_HANDOFF: "1"
  };
  s.batches++;
  const who = { account: s.id, batch: s.batchNo };
  let ticks = 0;
  const t = setInterval(() => { collect(s.dir, idx, who); if (++ticks % 9 === 0) upload(sub); }, 5000);
  const r = await hostCommand(s, ["batch"], env, (limit + 6) * 60000);
  clearInterval(t);
  collect(s.dir, idx, who);
  if (r.timedOut || !s.host || s.host.exitCode !== null) { if (s.host) s.host.kill("SIGKILL"); s.host = null; }
  return Object.assign(r, { minutes: Math.round((Date.now() - started) / 60000) });
}

async function main() {
  const file = path.join(ROOT, env0.PROMPTS_FILE || "prompts/shorts_flow.json");
  if (env0.FLOW_ROTATE === "off" || String(env0.FLOW_BROWSER || "").toLowerCase() !== "camoufox") {
    console.log("FLOW ACCOUNT: rotation is off, account " + A.active() + " alone makes every picture");
    const r = cp.spawnSync(process.execPath, ["run_shorts_cloud.js"], { cwd: ROOT, stdio: "inherit", env: env0 });
    process.exit(r.status === null ? 1 : r.status);
  }
  const text = fs.readFileSync(file, "utf8");
  const prompts = JSON.parse(text);
  // the package file the Library key is made from (pass 2 runs on a retry file)
  let pkg = text;
  try { pkg = fs.readFileSync(path.join(ROOT, "prompts", "shorts_flow.json"), "utf8"); } catch (e) {}
  defaults();
  const runId = env0.GITHUB_RUN_ID || String(Date.now());
  const sub = (env0.SHORTS_DRIVE_SUB || "").trim();
  const budget = num(env0.SHORTS_BUDGET_MIN, 205) * 60000;
  const started = Date.now();
  const left = () => budget - (Date.now() - started);
  env0.FLOW_STEP_DEADLINE = String(started + budget);
  A.use(1);
  const l = A.ledger();
  const p = A.pickPair(l, runId);
  const random = String(env0.FLOW_RANDOM_BATCH || "on").trim().toLowerCase() !== "off";
  const fixed = Math.max(1, Math.min(10, Math.round(num(env0.SHORTS_CHUNK, 5))));
  const min = random ? Math.max(1, Math.min(10, Math.round(num(env0.FLOW_BATCH_MIN, 2)))) : fixed;
  const max = random ? Math.max(min, Math.min(10, Math.round(num(env0.FLOW_BATCH_MAX, 7)))) : fixed;
  const entry = { at: new Date().toISOString(), runId, package: crypto.createHash("sha1").update(pkg).digest("hex").slice(0, 10), scenes: prompts.length, pair: p.pair, batches: [] };
  rm(MINE); fs.mkdirSync(MINE, { recursive: true });
  console.log("ROTATION: pair " + A.PAIRS[p.pair].join("+") + " (logged in: " + (p.ids.join(", ") || "none") + "), batches of " + min + "-" + max);
  if (!["shorts_flow.json", "long_flow.json"].includes(path.basename(file))) console.log("ROTATION: this pass reads " + path.basename(file) + ", so scene numbers below are positions in that list");
  const slots = {};
  for (const id of p.ids) slots[id] = openSlot(id, pkg);

  let finished = false;
  const finish = async () => {
    if (finished) return;
    finished = true;
    for (const s of Object.values(slots)) {
      try { await closeSlot(s); } catch (e) { warn("account " + s.id + " not closed cleanly: " + e.message); }
      for (const n of ["long_debug", "debug"]) { try { fs.cpSync(path.join(s.dir, n), path.join(ROOT, "long_debug", "account-" + s.id, n), { recursive: true }); } catch (e) {} }
    }
    publish(KEEP); publish(FINAL);
    fs.writeFileSync(path.join(FINAL, "manifest.json"), JSON.stringify({ made: made().size, batches: entry.batches }, null, 1));
    entry.made = made().size;
    entry.missing = prompts.map((_, i) => i + 1).filter((n) => !made().has(n - 1));
    l.runs.push(entry); A.save(l);
    fs.mkdirSync(path.join(ROOT, "long_debug"), { recursive: true });
    fs.writeFileSync(path.join(ROOT, "long_debug", "rotation_ledger.json"), JSON.stringify(l, null, 1));
    for (const id of Object.keys(slots)) console.log("FLOW ACCOUNT SUMMARY: account " + id + " made scenes " + nums(Object.keys(owner).map(Number).filter((i) => owner[i].account === Number(id))));
    console.log("FLOW ACCOUNT SUMMARY: not made by Flow in this pass: " + nums(prompts.map((_, i) => i).filter((i) => !made().has(i))));
    const map = {};
    for (const i of Object.keys(owner)) map["scene_" + (Number(i) + 1)] = owner[i];
    fs.writeFileSync(path.join(ROOT, "long_debug", "picture_accounts_" + path.basename(file)), JSON.stringify(map, null, 1));
  };
  for (const sig of ["SIGINT", "SIGTERM"]) process.once(sig, () => { finish().finally(() => process.exit(1)); });

  const waitRange = String(env0.FLOW_BLOCK_WAITS).split(/[-,]/).map(Number);
  const pending = prompts.map((_, i) => i); // scenes still to make; what a turn misses goes back to the FRONT
  const tries = {};                         // scenes that failed without a block
  let lastSolo = 0, b = 0, empty = 0, abort = "", code = 0, last = null, retrying = false;
  const rest = async (secs) => {            // wait, browsing in the last used account's browser
    if (last && last.host && secs >= 40) await hostCommand(last, ["pause", String(Math.round(secs))], {}, (secs + 90) * 1000);
    else await sleep(secs);
  };
  while (pending.length && !abort) {
    const alive = Object.values(slots).filter((s) => !s.dead);
    if (!alive.length || left() < 12 * 60000) { warn((alive.length ? "no time left" : "no working account") + ", other providers make the rest"); break; }
    if (b > 0 && !retrying) {
      const secs = Math.min(between(num(env0.SHORTS_PAUSE_MIN, 2), num(env0.SHORTS_PAUSE_MAX, 6)) * 60, Math.max(0, left() / 1000 - 12 * 60));
      console.log("ROTATION: pause " + Math.round(secs / 6) / 10 + " min before the next batch");
      await rest(secs);
    }
    // only accounts that are not waiting out a block; the other one keeps generating alone meanwhile
    let fit = alive.filter((s) => s.coolUntil <= Date.now());
    if (!fit.length) {
      const wake = Math.min(...alive.map((s) => s.coolUntil));
      if (wake - Date.now() > left() - 12 * 60000) { warn("every account is waiting out a block and no time is left"); break; }
      console.log("ROTATION: every account is waiting out a block, " + Math.round((wake - Date.now()) / 6000) / 10 + " min");
      await rest(Math.max(0, wake - Date.now()) / 1000);
      await sleep(Math.max(0, wake - Date.now()) / 1000);
      fit = alive.filter((s) => s.coolUntil <= Date.now());
    }
    const batch = pending.splice(0, A.batchSizes(pending.length, min, max)[0]);
    const queue = A.splitBatch(batch, fit.map((s) => s.id), l.load, lastSolo, { mode: env0.FLOW_ROTATE_MODE });
    lastSolo = queue.length === 1 ? queue[0].id : 0;
    const how = queue.length === 1 ? "whole batch to one account" : "shared";
    const rec = { batch: ++b, size: batch.length, how, parts: [] };
    entry.batches.push(rec);
    const using = queue.length === 1 ? "ONE account (" + queue[0].id + ")" : "BOTH accounts (" + queue.map((q) => q.id).join(" and ") + ")";
    console.log("ROTATION: batch " + b + " uses " + using + " -> " + queue.map((q) => "account " + q.id + ": scenes " + nums(q.idx)).join(" | "));
    const back = [];
    retrying = false;
    for (let n = 0; n < queue.length; n++) {
      const s = slots[queue[n].id];
      const idx = queue[n].idx;
      if (left() < 12 * 60000) { back.push(...idx); continue; }
      let offline = false;
      const netEnd = Date.now() + Math.min(num(env0.SHORTS_NET_WAIT_MIN, 600) * 60000, left() - 10 * 60000);
      while (!(await online()) && Date.now() < netEnd) await sleep(15);
      if (!(await online())) { abort = "no internet"; break; }
      if (n > 0) await sleep(num(env0.FLOW_DELAY_MIN, 45));
      const watch = setInterval(async () => { if (!(await online())) offline = true; }, 15000);
      s.batchNo = b;
      console.log("FLOW ACCOUNT " + s.id + ": starting batch " + b + ", scenes " + nums(idx));
      const r = await runPart(s, idx, prompts, Math.floor(left() / 60000), sub);
      clearInterval(watch);
      last = s; code = r.code;
      const blocked = !offline && (fs.existsSync(path.join(s.dir, "debug", "blocked-final.flag")) || s.blocks.streak() > 0);
      try { fs.cpSync(path.join(s.dir, "debug"), path.join(s.dir, "long_debug", "batch-" + pad(b) + "-" + n), { recursive: true }); } catch (e) {}
      const got = idx.filter((i) => made().has(i)).length;
      console.log("FLOW ACCOUNT " + s.id + ": finished batch " + b + ", made " + nums(idx.filter((i) => made().has(i))) + ", not made " + nums(idx.filter((i) => !made().has(i))) + (blocked ? " (blocked)" : ""));
      l.load[s.id] = (l.load[s.id] || 0) + got;
      // the Flow tab stays; it is loaded again only after a timeout, a turn with nothing and no block, or a long cooldown
      s.reuse = !r.timedOut && (got > 0 || blocked);
      let waitMin = 0;
      if (blocked) {
        const cool = s.blocks.takeCooldown(); // 3 in a row for THIS account: 15-25 min
        if (cool) { s.reuse = false; waitMin = cool.ms / 60000; }
        else waitMin = between(waitRange[0] || 4, waitRange[1] || waitRange[0] || 8);
        s.coolUntil = Date.now() + waitMin * 60000;
        console.log("ROTATION: account " + s.id + " flagged, it waits " + Math.round(waitMin * 10) / 10 + " min; the other account goes on");
      }
      if (got) s.fails = 0; else if (!blocked && !offline && ++s.fails >= 2) { s.dead = true; warn("account " + s.id + " made nothing twice in a row (login or page problem), out for this pass"); }
      rec.parts.push({ account: s.id, scenes: idx.map((i) => i + 1), asked: idx.length, made: got, blocked, waitMin: Math.round(waitMin), minutes: r.minutes, exit: r.code });
      upload(sub);
      for (const i of idx) {
        if (made().has(i)) continue;
        if (!blocked && !offline) tries[i] = (tries[i] || 0) + 1;
        if ((tries[i] || 0) < 2) { back.push(i); retrying = true; }
      }
      empty = got ? 0 : empty + 1;
    }
    pending.unshift(...back.sort((x, y) => x - y));
    if (empty >= 12) { warn("12 turns in a row made nothing, stopping"); break; }
  }
  await finish();
  if (uploading) await new Promise((r) => uploading.on("close", r));
  upload(sub);
  console.log("ROTATION: " + entry.made + " of " + prompts.length + " pictures made");
  const none = entry.made < prompts.length && (abort || !p.ids.length);
  if (none && env0.GITHUB_OUTPUT) fs.appendFileSync(env0.GITHUB_OUTPUT, "flow_aborted=true\nflow_abort_reason=" + (abort || "no Flow account available") + "\n");
  process.exitCode = none ? 3 : (entry.made === prompts.length ? 0 : code);
}

main().catch((e) => { console.log("::error::ROTATION: " + ((e && e.stack) || e)); process.exit(1); });
