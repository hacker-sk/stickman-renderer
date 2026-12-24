#!/usr/bin/env node
// Account rotation for the long landscape video: rotate.js (the Shorts rotation) with a few lines changed IN MEMORY, so both use the same
// logic. Started by long_guard.js in place of run_long_cloud.js when 2 or more Flow accounts have a saved login.
// Differences: prompts long/long_flow.json, pictures go straight into long_images/scene_NNN (finished ones are skipped), and the run STOPS
// when every working account has had 3 "unusual activity" blocks in a row (long_autorerun.yml restarts it, and the restart takes the other pair).
// Fallback: an anchor not found, or a crash = run_long_cloud.js with account 1, as before. FLOW_ROTATE=off switches rotation off.
"use strict";
const fs = require("fs");
const path = require("path");
const cp = require("child_process");
const Module = require("module");
const ROOT = __dirname;
const e = process.env;
const RUN = (e.GITHUB_RUN_ID || "local") + "-" + (e.GITHUB_RUN_ATTEMPT || "1");
const STOP = path.join(ROOT, "long_debug", "rotation_stop.flag");
const STOP_MSG = "::error::3 blocks in a row: stopping the whole run (every working account is blocked). The images made so far are kept.";

function fallback(why) {
  console.log("::warning::rotate_long.js: " + why + " - running without rotation");
  const r = cp.spawnSync(process.execPath, ["run_long_cloud.js"], { cwd: ROOT, stdio: "inherit", env: Object.assign({}, e, { FLOW_ROTATE: "off" }) });
  process.exit(r.status === null ? 1 : r.status);
}
try { if (RUN !== "local-1" && fs.readFileSync(STOP, "utf8") === RUN) { console.log("::error::Run already stopped after repeated blocks - Flow is not opened"); process.exit(1); } } catch (x) {}

e.SHORTS_BUDGET_MIN = e.LONG_BUDGET_MIN || "205";
e.SHORTS_DRIVE_SUB = e.LONG_DRIVE_SUB || "";
global.__long = {
  signedOut(file, from) { try { return /accounts\.google\.com\/[^"\s]*(signin|ServiceLogin)|login session is signed out/i.test(fs.readFileSync(file).subarray(from).toString("utf8")); } catch (x) { return false; } },
  size(file) { try { return fs.statSync(file).size; } catch (x) { return 0; } },
  stop() { try { fs.mkdirSync(path.dirname(STOP), { recursive: true }); fs.writeFileSync(STOP, RUN); } catch (x) {} console.log(STOP_MSG); },
  cleanup() { const h = e.HOME ? path.resolve(e.HOME, "Downloads") : ""; if (h.startsWith(path.join(ROOT, "home"))) fs.rmSync(h, { recursive: true, force: true }); },
  fallback
};

const CHANGES = [
  ['const MINE = path.join(ROOT, "rotate_keep");', 'const MINE = path.join(ROOT, "long_images");'],
  ['padStart(2, "0")', 'padStart(3, "0")'],
  ['env0.PROMPTS_FILE || "prompts/shorts_flow.json"', '"long/long_flow.json"'],
  ['["run_shorts_cloud.js"]', '["run_long_cloud.js"]'],
  ['try { pkg = fs.readFileSync(path.join(ROOT, "prompts", "shorts_flow.json"), "utf8"); } catch (e) {}', ''],
  // plain prompt strings for the batch, as run_long.js sends them
  ['const prompts = JSON.parse(text);', 'const prompts = JSON.parse(text).map((x) => (typeof x === "string" ? x : x.prompt));'],
  // a restart by long_autorerun.yml keeps the run id: count the attempt, so it moves to the other pair (pass 2 keeps its pair)
  ['const runId = env0.GITHUB_RUN_ID || String(Date.now());', 'const runId = (env0.GITHUB_RUN_ID || String(Date.now())) + "-" + (env0.GITHUB_RUN_ATTEMPT || "1");'],
  // the same "picture exists" rule as run_long.js --check: a broken small file is made again
  ['const made = () => new Set(ls(MINE).map((f) => sceneNo(f) - 1));', 'const made = () => new Set(ls(MINE).filter((f) => fs.statSync(path.join(MINE, f)).size > 10000).map((f) => sceneNo(f) - 1));'],
  // long_images holds the finished pictures: it is never emptied
  ['rm(MINE); fs.mkdirSync(MINE, { recursive: true });', 'fs.mkdirSync(MINE, { recursive: true });'],
  ['const pending = prompts.map((_, i) => i);', 'const pending = prompts.map((_, i) => i).filter((i) => !made().has(i));'],
  ['publish(KEEP); publish(FINAL);', 'global.__long.cleanup();'],
  ['fs.writeFileSync(path.join(FINAL, "manifest.json"), JSON.stringify({ made: made().size, batches: entry.batches }, null, 1));', ''],
  ['fs.statSync(src).size < 3000', 'fs.statSync(src).size <= 10000'],
  ['if (left() < 12 * 60000) { back.push(...idx); continue; }', 'if (abort || left() < 12 * 60000) { back.push(...idx); continue; }'],
  ['const r = await runPart(s, idx, prompts,', 'const errFile = path.join(s.dir, "long_debug", "flow_errors.jsonl"), errFrom = global.__long.size(errFile);\n      const r = await runPart(s, idx, prompts,'],
  ['if (cool) { s.reuse = false; waitMin = cool.ms / 60000; }', 'if (cool) { s.tripped = true; s.reuse = false; waitMin = cool.ms / 60000; }'],
  ['if (got) s.fails = 0; else if', 'if (got) s.tripped = false;\n      else if (global.__long.signedOut(errFile, errFrom)) { s.dead = true; warn("account " + s.id + " is SIGNED OUT: run Flow Cloud Login Refresh for it"); }\n      if (got) s.fails = 0; else if'],
  ['upload(sub);\n      for (const i of idx) {', 'upload(sub);\n      const working = Object.values(slots).filter((x) => !x.dead);\n      if (!abort && working.length && working.every((x) => x.tripped)) { abort = "blocked"; global.__long.stop(); }\n      for (const i of idx) {'],
  ['process.exitCode = none ? 3 : (entry.made === prompts.length ? 0 : code);', 'process.exitCode = entry.made === prompts.length ? 0 : 1;'],
  ['main().catch((e) => { console.log("::error::ROTATION: " + ((e && e.stack) || e)); process.exit(1); });', 'main().catch((e) => { console.log("::error::ROTATION: " + ((e && e.stack) || e)); global.__long.fallback("rotation crashed"); });']
];
let src = "";
try { src = fs.readFileSync(path.join(ROOT, "rotate.js"), "utf8").replace(/\r\n/g, "\n").replace(/^#!.*\n/, ""); } catch (x) { fallback("rotate.js not readable"); }
const bad = CHANGES.filter((c) => src.split(c[0]).length !== 2);
if (bad.length) fallback("rotate.js changed, anchor not found: " + bad[0][0].slice(0, 60));
for (const [from, to] of CHANGES) src = src.replace(from, () => to);
const file = path.join(ROOT, "rotate.js");
const m = new Module(file, module);
m.filename = file;
m.paths = Module._nodeModulePaths(ROOT);
m._compile(src, file);
