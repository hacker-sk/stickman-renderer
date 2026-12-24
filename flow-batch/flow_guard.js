"use strict";
// Safety guard for the Flow runners. Like the run_*_cloud.js wrappers it changes sources IN MEMORY.
//   1. FLOW_BLOCK_STOP (3) "unusual activity" notices in a row. A saved image resets the count.
//      Long landscape video: STOP, no more retries, batches, rounds or passes in this run. Nothing here restarts it.
//      Shorts Flow Cloud (FLOW_BLOCK_MODE=cooldown, set by run_shorts_cloud.js): no stop; wait a random 15-25 min, then go on with the remaining tries.
//   2. Flow's placeholder (perlin.png) is never taken for a generated image (it made prompt 1 of a batch be sent twice).
//   3. Long video: every image is saved to long_images/ at once, so a cancelled run does not lose it.
//   4. Long video: a real block stays a block when the network also dropped during the session.
// Loaded by one require; child node processes get it through NODE_OPTIONS.
// 2026-12-19: the anchor of edit 2 follows run_flow_direct.js (onResponse now keeps the full address in a variable called full).
const fs = require("fs");
const path = require("path");
const Module = require("module");

const SELF = __filename.replace(/\\/g, "/");
// The block count (and the Shorts cooldown) is in block_state.js, so the Shorts runner can use it without loading this guard.
const { stopped, hit, saved, takeCooldown } = require("./block_state");
module.exports = { stopped, hit, saved, takeCooldown };

const G = "require(" + JSON.stringify(SELF) + ")";
const PH = "/\\/perlin\\.png|^https:\\/\\/www\\.gstatic\\.com\\//i";
const TARGETS = {
  "run_flow_direct.js": [
    ["async function main() {\n", "async function main() {\n  if (" + G + ".stopped()) { console.log(\"::error::Run already stopped after repeated blocks - Flow is not opened\"); process.exit(1); }\n"],
    ["const key = normUrl(full);", "if (" + PH + ".test(full)) return;\n      const key = normUrl(full);"],
    ["for (const x of imgs.slice(0, 4)) {", "for (const x of imgs.filter((y) => !" + PH + ".test(y.src)).slice(0, 4)) {"],
    ["return \"blocked\"; // cur stays set", G + ".hit();\n      return \"blocked\"; // cur stays set"],
    ["while (blockRetriesUsed < BLOCK_RETRIES) {", "while (blockRetriesUsed < BLOCK_RETRIES && !" + G + ".stopped()) {"],
    ["return \"saved\";", G + ".saved();\n  return \"saved\";"],
    // Shorts cooldown: the long wait is added to the batch time budget, so the remaining retries still run after it
    ["const BUDGET_MS = ", "let BUDGET_MS = "],
    ["const waitMs = blockWaitSec(n) * 1000;", "const cool = " + G + ".takeCooldown();\n      if (cool && !cool.room) { console.log(\"::warning::No time left in this step for the block cooldown\"); break; }\n      if (cool) BUDGET_MS += cool.ms;\n      const waitMs = cool ? cool.ms : blockWaitSec(n) * 1000;"]
  ],
  "run_long.js": [
    ["FLOW_COUNT: \"1\", ", "FLOW_COUNT: \"1\", FLOW_SCENE_IDS: list.join(\",\"), "],
    ["globalThis.__netLost = netLostSince(__sessStart);", "globalThis.__netLost = !blocked && netLostSince(__sessStart);"],
    ["if (!blocked && !fatal && got === 0 && ", "got = list.filter((p) => have(p)).length;\n  if (!blocked && !fatal && got === 0 && "],
    ["if (!miss.length) break;", "if (!miss.length) break;\n  if (" + G + ".stopped()) { blocked = true; break; }"]
  ]
};

if (!global.__flowGuard) {
  global.__flowGuard = true;
  if (String(process.env.NODE_OPTIONS || "").indexOf("flow_guard.js") === -1) {
    process.env.NODE_OPTIONS = ((process.env.NODE_OPTIONS || "") + " --require \"" + SELF + "\"").trim();
  }
  const orig = Module.prototype._compile;
  Module.prototype._compile = function (content, filename) {
    const name = filename && path.dirname(path.resolve(filename)) === __dirname ? path.basename(filename) : "";
    if (TARGETS[name]) {
      content = content.replace(/\r\n/g, "\n");
      for (const [from, to] of TARGETS[name]) {
        const n = content.split(from).length - 1;
        // fail loudly: running without the stop guard is worse than not running
        if (n !== 1) throw new Error("flow_guard.js: anchor found " + n + " time(s) in " + name + " (expected 1): " + from.trim());
        content = content.replace(from, () => to);
      }
      console.log("flow_guard.js applied to " + name);
    }
    return orig.call(this, content, filename);
  };
}

// 2026-12-17: loud, detailed problem reports for the Flow direct engine (Hindi shorts AND the long landscape video, every process that gets this
// guard). Unusual activity, not signed in, prompt box, settings, scenes without image: see direct_error_log.js. Never stops a run.
try { require("./direct_error_log"); } catch (e) { console.log("::warning::direct_error_log.js not loaded (" + String(e && e.message).slice(0, 120) + ") - the detailed problem reports are off, the run is not affected"); }

// sign-out stop and the Shorts features for the long landscape video (long_guard.js)
try { require("./long_guard"); } catch (e) { console.log("::warning::long_guard.js not loaded (" + String(e && e.message).slice(0, 120) + ")"); }
