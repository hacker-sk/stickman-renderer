#!/usr/bin/env node
// Hindi Shorts on FLOW CLOUD (GitHub VM) with the DIRECT image engine: the SAME engine and settings the long landscape video uses
// (run_long_cloud.js), started on the Shorts batch runner (run_shorts_laptop.js) instead of the long one. run_shorts_laptop.js itself is not
// touched: only a few lines are changed IN MEMORY, exactly like run_long_cloud.js does with run_long_laptop.js.
//
// What it gives the Shorts job "Flow Cloud" (job flow in .github/workflows/shorts.yml, package image_mode "flow_cloud"):
//   - no ZAPI extension: every prompt is typed into Flow's own prompt box by run_flow_direct.js (human typing, FLOW_TYPE_MODE=type), one image
//     per prompt, the wait for one image is 7 minutes (FLOW_PROMPT_WAIT_SECONDS=420) counted from the moment the prompt is SENT (direct_wait_fix.js);
//   - the project step of the redesigned Flow (project_rotation.js: Projects tab / New project, fresh Library per run), the Flow agent side
//     panel is closed so the normal prompt box and the settings chip are on the page (flow_helpers.js), the SAME Flow tab for every batch
//     (flow_tab_keep.js), no reload between batches;
//   - batches of RANDOM size 2 to 7 pictures (2026-12-21, FLOW_BATCH_MIN / FLOW_BATCH_MAX, FLOW_RANDOM_BATCH=off = fixed SHORTS_CHUNK of 5; was: batches of 5 pictures, 45-90 s between two pictures, a random pause of 2-6 minutes between batches (spent browsing random sites like a
//     person, pause_browse.js), "unusual activity" retries inside the session as before;
//   - the pictures of every batch are kept in shorts_keep/ and put into downloads/final/scene_NN.* when the run ends (finalize), the same
//     files the "make" job already takes.
// BROWSER (2026-12-16): FLOW_BROWSER=camoufox (the default of the workflow, package key flow_cloud.browser) runs the batches in CAMOUFOX (stealth
// Firefox) exactly like the long landscape video does (run_long_cloud.js): this file starts camoufox_host.js, ONE process that owns ONE Camoufox
// browser for the whole run, and every batch / every pause between batches is sent to it (node camoufox_host.js batch / pause <seconds>). With the
// phone's Tailscale exit node (FLOW_PROXY, set by phone_exit.sh) only that browser goes through the phone's IP, and the host checks before every
// batch that the phone still answers. FLOW_BROWSER=chromium (package flow_cloud.browser "chromium") keeps the old Playwright Chromium way
// (ensure_browser.js, port 9333). Camoufox needs the direct engine. direct_wait_fix.js is normally a per-batch preload; the host runs every batch
// inside ONE process, so here the HOST is started with  node -r ./direct_wait_fix.js camoufox_host.js  and the fix hooks every batch the host loads
// (camoufox_host.js itself and the long video, which does not use the fix, are not touched).
// SAME RETRY SYSTEM AS THE LONG VIDEO (2026-12-16 audit): "unusual activity" waits inside a batch are random 4-8 minutes (FLOW_BLOCK_WAITS, like the
// long cloud job); a batch that is still blocked with NO picture after its in-session retries is not the end of the run any more: after a random
// 4-6 minute wait (spent browsing) Flow is loaded again and the SAME batch is tried again, up to SHORTS_EXTRA_ATTEMPTS = 10 extra attempts in
// the run (the long video's LONG_BLOCK_SESSIONS), as far as the time budget allows. The second pass in a fresh browser is in the workflow
// (shorts_retry.js plan / merge around a second run of this file on the missing scenes).
// LIVE SAVE + BACKGROUND DRIVE UPLOAD (like image_sidecar.js of the long video): every 5 seconds the pictures the running batch has finished are
// copied into shorts_keep/final under their real scene numbers (a picture is safe a few seconds after Flow delivered it, also when the run
// crashes or is cut off later), and every ~45 seconds, when something changed, shorts_keep/final is copied to Google Drive in a SEPARATE process
// (drive_upload.js, quick mode), so an upload never slows Flow down. Needs RCLONE_CONF and SHORTS_DRIVE_SUB (pass 1 only; pass 2 uses retry
// numbers and has no Drive folder). FLOW_SIDECAR=off switches live saving and the background upload off (then the old upload after each batch runs).
// INTERNET WATCH (like net_gate.js of the long video): net_gate.js watch runs next to the run and logs every offline / online event to
// long_debug/net_state.json. A batch during which the connection was lost is NOT counted as a Flow block and NOT as a failed batch (the 2-failed-batches
// guard); the run waits for the connection (SHORTS_NET_WAIT_MIN, 600 minutes by default in the workflow, never more than the time budget has left)
// and goes on, and the scenes that are still missing are made in pass 2. NET_WATCH=off switches the watcher off.
// Every value can be changed by the package (key flow_cloud, read by the workflow step "Flow settings from the package") or by repository
// variables; this file only supplies the defaults when the workflow passes nothing:
//   SHORTS_CHUNK 5 | SHORTS_PAUSE_MIN 2 | SHORTS_PAUSE_MAX 6 | FLOW_DELAY_MIN 45 | FLOW_DELAY_MAX 90 | FLOW_TYPE_MODE type |
//   SHORTS_BATCH_LIMIT_MIN 60 (one batch, room for the block retries) | SHORTS_BUDGET_MIN 205 (whole step) | FLOW_BLOCK_WAITS 4-8 |
//   SHORTS_EXTRA_ATTEMPTS 10.
// ERROR GUARDS (2026-12-15 review):
//   1. a model or aspect that Flow Direct does not accept would stop EVERY batch at once, so Flow would make nothing: such a value is reported and
//      the default is used instead;
//   2. typing is slow (about 0.16 s per character): the batch time limit is raised to what the longest batch needs, worked out from the real
//      prompts, and a line in the log says how long the whole run is expected to take against the time budget;
//   3. the time limit of a batch never goes past the time that is left of the step budget (the step would be killed and the batch pictures lost);
//   4. direct_wait_fix.js (preload): the wait for an image starts when the prompt is sent, not when typing starts;
//   5. two batches in a row that end with an error exit code and no picture (lost login, wrong Flow settings, prompt box not found: the same
//      error would repeat in every batch, each with its pause) stop the batches; the pictures made so far are kept and the other image providers
//      make the rest. A batch that lost the internet does not count.
// Started like the long job does:
//   Chromium:  xvfb-run -a bash -c "node ensure_browser.js && node run_shorts_cloud.js"   (the signed-in Playwright Chromium on port 9333, no extension)
//   Camoufox:  xvfb-run -a bash -c "node run_shorts_cloud.js"                              (no ensure_browser.js: the host starts the browser)
const fs = require("fs");
const path = require("path");
const cp = require("child_process");
const Module = require("module");

const ROOT = __dirname;
const FILE = path.join(ROOT, "run_shorts_laptop.js");
let src = fs.readFileSync(FILE, "utf8").replace(/\r\n/g, "\n").replace(/^#!.*\n/, "");

const dflt = (k, v) => { if (!String(process.env[k] || "").trim()) process.env[k] = String(v); };
const CAMOUFOX = String(process.env.FLOW_BROWSER || "").trim().toLowerCase() === "camoufox";
process.env.FLOW_ENGINE = "direct";
dflt("FLOW_TYPE_MODE", "type");               // type every prompt key by key (human_type.js)
dflt("FLOW_PROMPT_WAIT_SECONDS", "420");      // the wait for one image (counted from the send, see direct_wait_fix.js)
process.env.FLOW_BLOCK_MODE = "cooldown";         // 3 blocks in a row: wait 15-25 min and go on (the long video stops instead), see block_state.js
dflt("FLOW_BLOCK_WAITS", "4-8");              // minutes between the in-session "unusual activity" retries, random (the long cloud job uses 4-8)
dflt("FLOW_DELAY_MIN", "45");
dflt("FLOW_DELAY_MAX", "90");
dflt("SHORTS_CHUNK", "5");
dflt("SHORTS_PAUSE_MIN", "2");
dflt("SHORTS_PAUSE_MAX", "6");
dflt("SHORTS_BATCH_LIMIT_MIN", "60");
dflt("SHORTS_BUDGET_MIN", "205");
if (CAMOUFOX) dflt("FLOW_LAUNCH", "live");     // the long video's batches always carry FLOW_LAUNCH=live; the host replaces its environment with the batch's
const EXTRA = (() => { const x = parseFloat(process.env.SHORTS_EXTRA_ATTEMPTS); return Number.isFinite(x) ? Math.max(0, Math.min(20, Math.round(x))) : 10; })();

// ---- guard 1: model and aspect of the package ----
try {
  const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, "config.json"), "utf8"));
  const model = String(process.env.FLOW_MODEL || "").trim();
  if (model) {
    const chk = require("./flow_utils").validateModel(model, cfg.allowedModels);
    if (!chk.ok) {
      console.log("::warning::run_shorts_cloud.js: the Flow model '" + model + "' is not accepted (" + chk.reason + "), using Nano Banana 2.1 instead. Allowed models are listed in flow-batch/config.json (allowedModels).");
      process.env.FLOW_MODEL = "Nano Banana 2.1";
    }
  }
  const aspect = String(process.env.FLOW_ASPECT || "").trim();
  if (aspect && !require("./flow_helpers").resolveAspect(aspect)) {
    console.log("::warning::run_shorts_cloud.js: the Flow aspect '" + aspect + "' is not understood (use 3:4, 4:3, 9:16, 16:9, 1:1, portrait, landscape or square), using 3:4 instead.");
    process.env.FLOW_ASPECT = "3:4";
  }
} catch (e) {
  console.log("::warning::run_shorts_cloud.js: the model and aspect check was skipped (" + String(e && e.message).slice(0, 100) + ")");
}

// ---- guard 2: how long will this run take? ----
try {
  const pf = path.join(ROOT, process.env.PROMPTS_FILE || "prompts/shorts_flow.json");
  const list = JSON.parse(fs.readFileSync(pf, "utf8")).map((p) => String(typeof p === "string" ? p : ((p && p.prompt) || "")));
  const mode = String(process.env.FLOW_TYPE_MODE || "type").toLowerCase();
  const typeSec = (t) => (mode === "paste" ? 0 : ((mode === "type" || t.length < 60) ? t.length : 45) * 0.16);
  const rb = String(process.env.FLOW_RANDOM_BATCH || "on").trim().toLowerCase() !== "off";
  // random batches: the longest possible batch is FLOW_BATCH_MAX, the average one (FLOW_BATCH_MIN+MAX)/2 is used for the batch count
  const chunk = rb ? Math.max(1, Math.round(((parseFloat(process.env.FLOW_BATCH_MIN) || 2) + (parseFloat(process.env.FLOW_BATCH_MAX) || 7)) / 2))
    : Math.max(1, Math.min(10, Math.round(parseFloat(process.env.SHORTS_CHUNK) || 5)));
  const worstChunk = rb ? Math.max(chunk, parseFloat(process.env.FLOW_BATCH_MAX) || 7) : chunk;
  const delayAvg = ((parseFloat(process.env.FLOW_DELAY_MIN) || 45) + (parseFloat(process.env.FLOW_DELAY_MAX) || 90)) / 2;
  const pauseAvg = ((parseFloat(process.env.SHORTS_PAUSE_MIN) || 2) + (parseFloat(process.env.SHORTS_PAUSE_MAX) || 6)) / 2;
  const IMAGE_S = 150; // one image takes about 2.5 minutes to appear
  let worst = 0, total = 0, batches = 0, typing = 0;
  for (let s = 0; s < list.length; s += chunk) {
    const part = list.slice(s, s + chunk);
    const ty = part.reduce((a, t) => a + typeSec(t), 0);
    const min = (ty + part.length * (IMAGE_S + delayAvg)) / 60;
    worst = Math.max(worst, min);
    total += min;
    typing += ty / 60;
    batches++;
  }
  total += Math.max(0, batches - 1) * pauseAvg;
  if (worstChunk > chunk) {   // a random batch can be as big as FLOW_BATCH_MAX: size the time limit for the slowest such window of prompts
    for (let s = 0; s + 1 <= list.length; s++) {
      const part = list.slice(s, s + worstChunk);
      worst = Math.max(worst, (part.reduce((a, t) => a + typeSec(t), 0) + part.length * (IMAGE_S + delayAvg)) / 60);
    }
  }
  const need = Math.min(150, Math.ceil(worst + 25)); // 25 minutes of room for the "unusual activity" retries
  const have = parseFloat(process.env.SHORTS_BATCH_LIMIT_MIN) || 60;
  if (need > have) {
    process.env.SHORTS_BATCH_LIMIT_MIN = String(need);
    console.log("run_shorts_cloud.js: the longest batch needs about " + Math.round(worst) + " min (typing is slow), so the batch time limit is raised from " + have + " to " + need + " min");
  }
  const budget = parseFloat(process.env.SHORTS_BUDGET_MIN) || 205;
  console.log("run_shorts_cloud.js: " + list.length + " prompts in " + batches + " batches, about " + Math.round(total) + " min expected (" + Math.round(typing) + " min of it typing) against a budget of " + budget + " min" +
    (total > budget ? ". The last scenes will probably not be reached and the other image providers make them (type_mode \"mixed\" in the package key flow_cloud is about three times faster)" : ""));
} catch (e) {
  console.log("::warning::run_shorts_cloud.js: the time estimate was skipped (" + String(e && e.message).slice(0, 100) + ")");
}

// Code that is added to the end of run_shorts_laptop.js (as text, before main() starts): the live save, the background Drive upload and the
// internet-lost check. It uses what run_shorts_laptop.js defines (fs, path, cp, ROOT, KEEP, SCENE, harvest).
const INJECT = [
  "const __blocks = require(path.join(ROOT, 'block_state.js'));",
  "process.env.FLOW_STEP_DEADLINE = String(Date.now() + BUDGET_MS);",
  "// ---- added by run_shorts_cloud.js: live save + background Drive upload (like image_sidecar.js) and the internet-lost check (like net_gate.js) ----",
  "function __netLostSince(ts) {",
  "  try { if (cp.spawnSync(process.execPath, ['net_gate.js', 'check'], { cwd: ROOT, stdio: 'ignore' }).status !== 0) return true; } catch (e) {}",
  "  try { const s = JSON.parse(fs.readFileSync(path.join(ROOT, 'long_debug', 'net_state.json'), 'utf8')); return (s.events || []).some((e) => e.ev === 'offline' && Date.parse(e.t) >= ts); } catch (e) { return false; }",
  "}",
  "if (process.env.FLOW_SIDECAR !== 'off') {",
  "  const sub = (process.env.SHORTS_DRIVE_SUB || '').trim();",
  "  const canUp = !!sub && !!(process.env.RCLONE_CONF || '').trim();",
  "  let lastSig = '', uploading = false, lastUp = 0;",
  "  const sig = () => { try { return fs.readdirSync(KEEP).filter((f) => SCENE.test(f)).map((f) => f + ':' + fs.statSync(path.join(KEEP, f)).size).sort().join('|'); } catch (e) { return ''; } };",
  "  console.log('[sidecar] started: finished pictures are saved every 5 s, Drive upload every ~45 s in the background (' + (canUp ? 'upload on' : 'upload off: RCLONE_CONF or SHORTS_DRIVE_SUB missing') + ')');",
  "  setInterval(() => {",
  "    const b = globalThis.__liveBatch;",
  "    if (b) { try { harvest(b.start, b.len); } catch (e) {} }",
  "    if (!canUp || uploading) return;",
  "    if (Date.now() - lastUp < 45000 && !globalThis.__uploadNow) return;",
  "    const s = sig();",
  "    if (!s || s === lastSig) { globalThis.__uploadNow = false; return; }",
  "    uploading = true; lastUp = Date.now(); globalThis.__uploadNow = false;",
  "    try {",
  "      const c = cp.spawn(process.execPath, ['drive_upload.js', sub], { cwd: ROOT, stdio: 'inherit', env: Object.assign({}, process.env, { UPLOAD_QUICK: '1', UPLOAD_SRC: KEEP, GITHUB_OUTPUT: '' }) });",
  "      c.on('close', (code) => { uploading = false; if (code === 0) { lastSig = s; console.log('[sidecar] Drive copy is up to date (' + s.split('|').length + ' picture(s))'); } else console.log('::warning::[sidecar] Drive upload not done, tried again later'); });",
  "      c.on('error', () => { uploading = false; });",
  "    } catch (e) { uploading = false; }",
  "  }, 5000).unref();",
  "}",
  'main().catch((e) => { console.log("::error::" + (e && e.stack || e)); process.exit(1); });'
].join("\n");

const RANDOM_BATCH = String(process.env.FLOW_RANDOM_BATCH || "on").trim().toLowerCase() !== "off";
const RANDOM_PLAN = [
  '  const __BMIN = Math.max(1, parseInt(process.env.FLOW_BATCH_MIN || "2", 10) || 2);',
  '  const __BMAX = Math.max(__BMIN, parseInt(process.env.FLOW_BATCH_MAX || "7", 10) || 7);',
  '  const __plan = [];',
  '  for (let __left = prompts.length; __left > 0;) {',
  '    let __s = __BMIN + Math.floor(Math.random() * (__BMAX - __BMIN + 1));',
  '    if (__s >= __left) __s = __left;',
  '    else if (__left - __s < __BMIN) __s = __left <= __BMAX ? __left : Math.max(__BMIN, __left - __BMIN);',
  '    __plan.push(__s);',
  '    __left -= __s;',
  '  }',
  '  const total = __plan.length;',
  '  console.log("== random batch plan: " + __plan.join(", ") + " (" + total + " batches, " + prompts.length + " picture(s))");'
].join("\n");
const CHANGES = [
  // a block cooldown inside a batch does not count against the batch time limit
  { name: "batch kill time allows the cooldown", from: "(limitMin + 6) * 60000 && !timedOut", to: "(limitMin + 6) * 60000 + __blocks.cooledSince(started) && !timedOut" },
  // blocks in a row that are still pending when a batch ends (no retry left in it): cool down before the next batch (also at the start of pass 2)
  { name: "cooldown before the next batch", from: '    wipe();\n    fs.mkdirSync(path.join(ROOT, "prompts")', to: '    const cool = __blocks.takeCooldown();\n    if (cool && !cool.room) { console.log("::warning::No time left in this step for the block cooldown, stopping the batches here"); break; }\n    if (cool) { const whyCool = await pauseWatch(Math.round(cool.ms / 1000)); if (whyCool) { abortReason = whyCool; break; } reuse = false; }\n    wipe();\n    fs.mkdirSync(path.join(ROOT, "prompts")' },
  // every batch runs the direct script instead of the extension script (same -r preloads: signed-in browser, same Flow tab), plus the human typing layer and the wait fix
  { name: "direct engine (no extension)", from: '"./flow_tab_keep.js", "run_flow_patched.js"]', to: '"./flow_tab_keep.js", "-r", "./human_type_preload.js", "-r", "./direct_wait_fix.js", "run_flow_direct.js"]' },
  // the Shorts runner caps the pause between batches at 5 minutes; the long video engine pauses up to 6
  { name: "pause minimum cap", from: "const PAUSE_MIN = Math.min(5, Math.max(0, num(process.env.SHORTS_PAUSE_MIN, 1.5)));", to: "const PAUSE_MIN = Math.min(10, Math.max(0, num(process.env.SHORTS_PAUSE_MIN, 2)));" },
  { name: "pause maximum cap", from: "const PAUSE_MAX = Math.min(5, Math.max(PAUSE_MIN, num(process.env.SHORTS_PAUSE_MAX, 3)));", to: "const PAUSE_MAX = Math.min(10, Math.max(PAUSE_MIN, num(process.env.SHORTS_PAUSE_MAX, 6)));" },
  // the direct script has its own time budget per batch (FLOW_MAX_WAIT_MIN, default 90): give it the batch limit of the runner
  { name: "batch time budget", from: "FLOW_STEP_LIMIT_MIN: String(limit),", to: "FLOW_STEP_LIMIT_MIN: String(limit),\n      FLOW_MAX_WAIT_MIN: String(limit)," },
  // guard 3: a batch never gets more time than the step budget has left (minus 8 minutes: the runner stops a batch 6 minutes after its limit)
  { name: "batch limit fits the time left", from: "const limit = ci === 0 ? FIRST_LIMIT_MIN : BATCH_LIMIT_MIN;", to: "const limit = Math.max(8, Math.min(ci === 0 ? FIRST_LIMIT_MIN : BATCH_LIMIT_MIN, Math.floor((BUDGET_MS - (Date.now() - started)) / 60000) - 8));" },
  // internet watch: the wait for the connection before a batch never goes past the time budget that is left
  { name: "wait for the internet within the budget", from: "if (!(await waitOnline(NET_WAIT_MIN))) {", to: "if (!(await waitOnline(Math.min(NET_WAIT_MIN, Math.max(1, Math.floor((BUDGET_MS - (Date.now() - started)) / 60000) - 10))))) {" },
  // live save: the pictures of the running batch are copied into shorts_keep/final every 5 s (INJECT); the internet-lost check runs after every batch
  { name: "live batch + internet-lost check", from: "const r = await runBatch(env, limit);",
    to: "globalThis.__batchStart = Date.now();\n    globalThis.__liveBatch = { start: start, len: list.length };\n    const r = await runBatch(env, limit);\n    globalThis.__liveBatch = null;\n    globalThis.__netLost = __netLostSince(globalThis.__batchStart);\n    if (globalThis.__netLost) console.log('::warning::Internet / GitHub connection was lost during this batch - not counted as a Flow block or as a failed batch. The run waits for the connection before the next batch; scenes still missing are made in pass 2.');" },
  // a batch that lost the internet is not a Flow block (so no extra attempt and no stop for "still blocked")
  { name: "internet lost is not a block", from: 'const blocked = fs.existsSync(path.join(DEBUG, "blocked-final.flag"));', to: 'const blocked = !globalThis.__netLost && fs.existsSync(path.join(DEBUG, "blocked-final.flag"));' },
  // the batch upload to Drive is the background uploader's job now (the old synchronous upload stays when FLOW_SIDECAR=off)
  { name: "upload after a batch = background uploader", from: "if (got > 0 && sub) quickUpload(sub);", to: "if (got > 0 && sub) { if (process.env.FLOW_SIDECAR !== 'off') globalThis.__uploadNow = true; else quickUpload(sub); }" },
  // guard 5: the same error in every batch (lost login, wrong settings, prompt box not found) must not repeat for the whole step; lost internet does not count
  { name: "stop after 2 failed batches in a row", from: "if (r.abort) { abortReason = r.abort; break; }", to: "if (r.abort) { abortReason = r.abort; break; }\n    if (got === 0 && r.code && !r.timedOut && !blocked && !globalThis.__netLost) { globalThis.__cloudFails = (globalThis.__cloudFails || 0) + 1; if (globalThis.__cloudFails >= 2) { console.log('::warning::run_shorts_cloud.js: 2 batches in a row ended with exit code ' + r.code + ' and made nothing (login, Flow settings or prompt box, see the batch log above) - stopping the batches, the other image providers make the rest.'); break; } } else if (!globalThis.__netLost) { globalThis.__cloudFails = 0; }" },
  // the long video's extra attempts: a batch that is still blocked with NO picture after its in-session retries waits 4-6 minutes (browsing), loads Flow
  // again and tries the same batch again (up to EXTRA times in the run, as far as the time budget allows) instead of ending the run
  { name: "extra attempts after a blocked batch", from: 'if (blocked && got === 0) { console.log("::warning::Flow is still blocked after all retries and made nothing, stopping the batches here"); break; }',
    to: "if (blocked && got === 0) {\n      globalThis.__extraTries = (globalThis.__extraTries || 0) + 1;\n      if (globalThis.__extraTries > " + EXTRA + ") { console.log('::warning::Flow is still blocked after all retries and " + EXTRA + " extra attempts and made nothing, stopping the batches here'); break; }\n      const w = Math.round((4 + Math.random() * 2) * 60);\n      if (BUDGET_MS - (Date.now() - started) < w * 1000 + 12 * 60000) { console.log('::warning::Flow is still blocked and the time budget has no room for another attempt, stopping the batches here'); break; }\n      console.log('Flow is still blocked and made nothing: extra attempt ' + globalThis.__extraTries + ' of " + EXTRA + " after a ' + Math.round(w / 6) / 10 + ' min wait, Flow is loaded again');\n      const why2 = await pauseWatch(w);\n      if (why2) { abortReason = why2; break; }\n      reuse = false;\n      ci--;\n      continue;\n    }" },
  // RANDOM BATCH SIZES (2026-12-21, like the long landscape video, long_random_batches.js): every batch gets a random number of pictures between
  // FLOW_BATCH_MIN (default 2) and FLOW_BATCH_MAX (default 7), e.g. 4, 2, 7, 3, 6 (the last batch is not smaller than the minimum when that can be
  // avoided). FLOW_RANDOM_BATCH=off goes back to fixed batches of SHORTS_CHUNK. Pass 2 (only the missing scenes) gets its own random plan.
  ...(RANDOM_BATCH ? [
    { name: "random batches: plan", from: "  const total = Math.ceil(prompts.length / CHUNK);", to: RANDOM_PLAN },
    { name: "random batches: log", from: '" batches of " + CHUNK + ", pause "', to: '" batches (random " + __BMIN + "-" + __BMAX + " pictures each: " + __plan.join(", ") + "), pause "' },
    { name: "random batches: this batch", from: "    const start = ci * CHUNK;\n    const list = prompts.slice(start, start + CHUNK);", to: "    const start = __plan.slice(0, ci).reduce((a, b) => a + b, 0);\n    const list = prompts.slice(start, start + __plan[ci]);" }
  ] : []),
  // live save + background upload + internet-lost helper, defined before main() starts
  { name: "sidecar code", from: 'main().catch((e) => { console.log("::error::" + (e && e.stack || e)); process.exit(1); });', to: INJECT }
];
for (const c of CHANGES) {
  const n = src.split(c.from).length - 1;
  if (n !== 1) {
    console.error("::error::run_shorts_cloud.js: '" + c.name + "' found its anchor " + n + " time(s) in run_shorts_laptop.js (expected 1) - stopping. run_shorts_laptop.js changed; this wrapper needs an update.");
    process.exit(1);
  }
  src = src.replace(c.from, () => c.to);
}

// Continuous internet / GitHub watch (net_gate.js, the same watcher the long video starts): logs every offline / online event to long_debug/net_state.json.
// It stops by itself when this process is gone. NET_WATCH=off switches it off.
if (process.env.NET_WATCH !== "off") {
  try {
    const nw = cp.spawn(process.execPath, ["net_gate.js", "watch"], { cwd: ROOT, stdio: "inherit", env: Object.assign({}, process.env, { NET_PARENT: String(process.pid), GITHUB_OUTPUT: "" }) });
    nw.unref();
    process.on("exit", () => {
      try { nw.kill(); } catch (e) {}
      try { cp.spawnSync(process.execPath, ["net_gate.js", "end"], { cwd: ROOT, stdio: "ignore" }); } catch (e) {}   // only a run that ends by itself gets here
    });
  } catch (e) { console.log("::warning::run_shorts_cloud.js: internet watcher not started: " + String(e && e.message).slice(0, 120)); }
}

// ---- Camoufox (FLOW_BROWSER=camoufox): the same shared-browser engine as the long landscape video (run_long_cloud.js + camoufox_host.js) ----
// Starts camoufox_host.js and waits (synchronously: the code below runs spawn-based batches) until its browser is up.
// The host is started with the direct_wait_fix.js preload (-r): a Shorts prompt has 1500-3500 characters and takes minutes to type, so without it the wait for
// the image would already be over when the prompt is sent (the prompt would be typed and sent a second time). The preload hooks every load of
// run_flow_direct.js in the host process, so it applies to every batch.
function startCamoufoxHost() {
  const stateFile = path.join(ROOT, "long_debug", "camoufox_host.json");
  const failFile = path.join(ROOT, "long_debug", "camoufox_host.failed");
  try { fs.mkdirSync(path.dirname(stateFile), { recursive: true }); fs.rmSync(stateFile, { force: true }); fs.rmSync(failFile, { force: true }); } catch (e) {}
  const host = cp.spawn(process.execPath, ["-r", "./direct_wait_fix.js", "camoufox_host.js"], { cwd: ROOT, stdio: "inherit", env: process.env });
  host.unref();
  const sleepMs = (ms) => { try { Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms); } catch (e) {} };
  const end = Date.now() + 180000;
  while (!fs.existsSync(stateFile)) {
    if (fs.existsSync(failFile)) {
      console.error("::error::run_shorts_cloud.js: the Camoufox host could not start the browser: " + (() => { try { return fs.readFileSync(failFile, "utf8"); } catch (e) { return ""; } })());
      try { host.kill(); } catch (e) {}
      process.exit(1);
    }
    if (Date.now() > end) {
      console.error("::error::run_shorts_cloud.js: the Camoufox host was not ready after 180 s.");
      try { host.kill(); } catch (e) {}
      process.exit(1);
    }
    sleepMs(500);
  }
  // end of the run: the host saves the Google cookies, closes the browser and ends (synchronous, so the step does not end before that)
  process.on("exit", () => {
    try { cp.spawnSync(process.execPath, ["camoufox_host.js", "stop"], { cwd: ROOT, stdio: "inherit", env: process.env, timeout: 90000 }); } catch (e) {}
    try { host.kill(); } catch (e) {}
  });
}

if (CAMOUFOX) {
  // The batch command becomes  node camoufox_host.js batch  (the host runs run_flow_direct.js inside the one shared browser).
  const A = '["-r", "./use_profile_session.js", "-r", "./flow_tab_keep.js", "-r", "./human_type_preload.js", "-r", "./direct_wait_fix.js", "run_flow_direct.js"]';
  const n = src.split(A).length - 1;
  if (n !== 1) {
    console.error("::error::run_shorts_cloud.js: camoufox batch command found " + n + " time(s) in run_shorts_laptop.js (expected 1) - stopping. run_shorts_laptop.js changed; this wrapper needs an update.");
    process.exit(1);
  }
  src = src.replace(A, () => '["camoufox_host.js", "batch"]');
  // The pause between batches: pause_browse.js would attach over CDP (port 9333), which Firefox does not have, so the host browses in its own browser.
  // Not found = only a warning: the pauses are then plain waits.
  const P = '["pause_browse.js", String(seconds)]';
  const np = src.split(P).length - 1;
  if (np === 1) {
    src = src.replace(P, () => '["camoufox_host.js", "pause", String(seconds)]');
    console.log("run_shorts_cloud.js: pauses between batches browse inside the Camoufox host (camoufox_host.js pause)");
  } else {
    console.log("::warning::run_shorts_cloud.js: the pause command was found " + np + " time(s) in run_shorts_laptop.js (expected 1) - the pauses between batches will be plain waits (no browsing). run_shorts_laptop.js changed; this wrapper needs an update.");
  }
  startCamoufoxHost();
  console.log("run_shorts_cloud.js: CAMOUFOX browser - ONE shared browser for all batches (camoufox_host.js, with the direct_wait_fix.js preload); every batch is sent to the host" + (String(process.env.FLOW_PROXY || "").trim() ? " | browser traffic goes through the phone (FLOW_PROXY set)" : " | no FLOW_PROXY: the browser uses the VM network"));
}
console.log("run_shorts_cloud.js: Shorts batches on Flow Cloud with the DIRECT engine (typed prompts, no ZAPI extension; batches of " + process.env.SHORTS_CHUNK +
  ", " + process.env.FLOW_DELAY_MIN + "-" + process.env.FLOW_DELAY_MAX + " s between pictures, " + process.env.SHORTS_PAUSE_MIN + "-" + process.env.SHORTS_PAUSE_MAX +
  " min between batches, type mode " + process.env.FLOW_TYPE_MODE + ", in-session block waits " + process.env.FLOW_BLOCK_WAITS + " min, up to " + EXTRA + " extra attempts, live save " + (process.env.FLOW_SIDECAR === "off" ? "off" : "on") + ", internet watch " + (process.env.NET_WATCH === "off" ? "off" : "on") + ", same Flow tab for every batch, browser " + (CAMOUFOX ? "CAMOUFOX" : "Chromium") + ")");

const m = new Module(FILE, module);
m.filename = FILE;
m.paths = Module._nodeModulePaths(ROOT);
require.cache[FILE] = m;
m._compile(src, FILE);
