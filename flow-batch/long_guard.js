"use strict";
// Long landscape video: what the Shorts Flow Cloud already does, plus a stop on a signed-out Google session. Loaded by flow_guard.js.
//   1. Signed out: the run stops after that batch; later passes of the same workflow run do not start a batch.
//   2. 2 batches in a row end with an error and no image (not a block, internet fine): stop (as run_shorts_cloud.js).
//   3. 3 "unusual activity" blocks: wait 15-25 min and go on (FLOW_BLOCK_MODE=stop brings the old stop back).
//   4. The wait for an image starts when the prompt is sent (direct_wait_fix.js in the Camoufox host).
const fs = require("fs");
const path = require("path");
const Module = require("module");

const DIR = path.join(__dirname, "long_debug");
const ERRORS = path.join(DIR, "flow_errors.jsonl");
const FLAG = path.join(DIR, "signed_out.flag");
const RUN = (process.env.GITHUB_RUN_ID || "local") + "-" + (process.env.GITHUB_RUN_ATTEMPT || "1");
const SIGNED_OUT = /accounts\.google\.com\/[^"\s]*(signin|ServiceLogin)|login session is signed out/i;
const ENTRY = path.basename(process.argv[1] || "");

if (ENTRY === "run_long_cloud.js" && !process.env.FLOW_BLOCK_MODE) process.env.FLOW_BLOCK_MODE = "cooldown";

let size = 0, fails = 0;
const errorSize = () => { try { return fs.statSync(ERRORS).size; } catch (e) { return 0; } };
// a flag of an earlier workflow run is ignored (the login may have been refreshed since)
const signedOut = () => { try { return ENTRY === "run_long_cloud.js" && RUN !== "local-1" && fs.readFileSync(FLAG, "utf8") === RUN; } catch (e) { return false; } };
const before = () => { size = errorSize(); };
// true = no more batches
function after(got, blocked, status, netLost) {
  if (got > 0 || netLost) { fails = 0; return false; }
  let added = "";
  try { added = fs.readFileSync(ERRORS).subarray(size).toString("utf8"); } catch (e) {}
  if (SIGNED_OUT.test(added)) {
    try { fs.mkdirSync(DIR, { recursive: true }); fs.writeFileSync(FLAG, RUN); } catch (e) {}
    console.log("::error::SIGNED OUT: the saved Google session is dead. No more batches. Run 'Flow Cloud Login Refresh', then run this workflow again.");
    return true;
  }
  fails = status && !blocked ? fails + 1 : 0;
  if (fails < 2) return false;
  console.log("::error::2 batches in a row ended with an error and made no image (login, Flow settings or prompt box). Stopping.");
  return true;
}
module.exports = { signedOut, before, after };

const G = "require(" + JSON.stringify(__filename.replace(/\\/g, "/")) + ")";
const EDITS = [
  ["if (!miss.length) break;", "if (!miss.length) break;\n  if (" + G + ".signedOut()) { fatal = true; console.log(\"::error::Signed out earlier in this run - no batch is started\"); break; }"],
  ["function runChunk(round, ci, list) {", "function runChunk(round, ci, list) {\n  " + G + ".before();"],
  ["console.log(\"session \" + ci + \" kept \"", "if (" + G + ".after(got, blocked, r.status, globalThis.__netLost)) fatal = true;\n  console.log(\"session \" + ci + \" kept \""]
];
const orig = Module.prototype._compile;
Module.prototype._compile = function (content, filename) {
  if (filename && path.resolve(filename) === path.join(__dirname, "run_long.js")) {
    let s = content.replace(/\r\n/g, "\n");
    if (EDITS.every((e) => s.split(e[0]).length === 2)) {
      for (const [from, to] of EDITS) s = s.replace(from, () => to);
      content = s;
      console.log("long_guard.js applied to run_long.js");
    } else console.log("::warning::long_guard.js: anchor not found in run_long.js - the sign-out stop is OFF");
  }
  return orig.call(this, content, filename);
};

// the Camoufox host runs every batch inside itself, so the fix is loaded there
if (ENTRY === "camoufox_host.js" && !process.argv[2]) require("./direct_wait_fix");
