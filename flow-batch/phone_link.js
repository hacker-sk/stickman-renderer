"use strict";
// Long landscape video: the phone (Tailscale exit node) drops in the middle of a run. Loaded by long_guard.js.
// Before every batch: check the phone; while it is down, refresh the runner's Tailscale link and keep checking (PHONE_WAIT_MIN, default 30).
// Still down: NO batch is started and the run stops; long_autorerun.yml tries again later. The exit node is never cleared,
// so Flow traffic never goes out through the GitHub VM's IP.
// Changes sources in memory, like flow_guard.js. Shorts are not touched (only processes with LONG_BUDGET_MIN).
const fs = require("fs");
const os = require("os");
const path = require("path");
const cp = require("child_process");
const Module = require("module");

const FLAG = path.join(process.env.RUNNER_TEMP || os.tmpdir(), "flow_phone_down.flag");
const SOCK = "--socket=/tmp/tailscaled-flow.sock";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function ok(env) {
  const m = /^socks5h?:\/\/([^:/]+:\d+)$/i.exec(String((env || process.env).FLOW_PROXY || ""));
  if (!m) return true;
  try { return cp.spawnSync("curl", ["-fsS", "--max-time", "25", "--socks5-hostname", m[1], "-o", "/dev/null", "https://www.google.com/generate_204"], { timeout: 40000, stdio: "ignore" }).status === 0; }
  catch (e) { return false; }
}
function tailscale(args) {
  try { return cp.spawnSync("tailscale", [SOCK].concat(args), { encoding: "utf8", timeout: 30000 }); } catch (e) { return {}; }
}
function reconnect() {
  tailscale(["debug", "rebind"]);
  tailscale(["debug", "restun"]);
  try {
    const phone = Object.values(JSON.parse(tailscale(["status", "--json"]).stdout).Peer || {}).find((p) => p.ExitNode);
    if (phone) tailscale(["ping", "--c=3", "--timeout=5s", phone.TailscaleIPs[0]]);
  } catch (e) {}
}
const isDown = () => fs.existsSync(FLAG);
const clear = () => { try { fs.rmSync(FLAG, { force: true }); } catch (e) {} };

// true = start the batch, false = the phone stayed down
async function wait(env, log) {
  if (ok(env)) { clear(); return true; }
  const min = Math.max(1, parseInt(env.PHONE_WAIT_MIN || "30", 10) || 30);
  const end = Date.now() + min * 60000;
  log("::warning::the phone does not answer - no batch is started. Reconnecting and waiting up to " + min + " min. Check Tailscale and mobile data on the phone.");
  for (let n = 0; Date.now() < end; n++) {
    if (n % 3 === 0) reconnect();
    await sleep(20000);
    if (ok(env)) { clear(); log("the phone connection is back - starting the batch"); return true; }
  }
  try { fs.writeFileSync(FLAG, new Date().toISOString()); } catch (e) {}
  console.log("::error::Phone offline: stopping the run. The images made so far are kept.");
  return false;
}
module.exports = { ok, isDown, wait };

const P = "require(" + JSON.stringify(__filename.replace(/\\/g, "/")) + ")";
const BLOCKED = 'blocked = fs.existsSync(path.join(ROOT, "debug", "blocked-final.flag"));';
const EDITS = {
  "camoufox_host.js": [
    'try { await waitPhone(env); } catch (e) { log("phone guard error (ignored): " + short(e)); }',
    "if (!(await " + P + ".wait(env, log))) return 1;"
  ],
  // account rotation: a batch that lost the phone is not counted against the scene or the account
  "rotate.js": [
    "last = s; code = r.code;",
    "last = s; code = r.code;\n      if (" + P + ".isDown() || !" + P + ".ok()) offline = true;\n      if (" + P + ".isDown()) abort = \"phone offline\";"
  ],
  // one account, no rotation
  "run_long.js": [BLOCKED, "if (" + P + ".isDown()) fatal = true;\n  " + BLOCKED]
};

if (process.env.LONG_BUDGET_MIN) {
  if (path.basename(process.argv[1] || "") === "run_long_cloud.js") clear(); // a new pass tries the phone again
  const orig = Module.prototype._compile;
  Module.prototype._compile = function (content, filename) {
    const edit = EDITS[path.basename(filename || "")];
    if (edit) {
      const s = content.replace(/\r\n/g, "\n");
      if (s.split(edit[0]).length === 2) content = s.replace(edit[0], () => edit[1]);
      else console.log("::warning::phone_link.js: anchor not found in " + path.basename(filename) + " - the phone stop is OFF there");
    }
    return orig.call(this, content, filename);
  };
}
