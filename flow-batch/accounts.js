// 4 Flow accounts: storage, rotation plan and ledger. CLI: node accounts.js use <n> | status
// session/ always holds the ACTIVE account (so no other script changes); the others are parked in session/accounts/<n>/.
// Everything lives inside flow-batch/session, so the existing Flow Cloud session cache carries it between runs.
"use strict";
const fs = require("fs");
const path = require("path");

const SESS = path.join(__dirname, "session");
const PARK = path.join(SESS, "accounts");
const ACTIVE = path.join(SESS, "active_account.json");
const LEDGER = path.join(SESS, "rotation_ledger.json");
const SHARED = new Set(["accounts", "active_account.json", "rotation_ledger.json"]);
const COUNT = 4;
const PAIRS = [[1, 2], [3, 4]];
const REST_MS = 24 * 3600 * 1000; // rest after an "unusual activity" block

const readJson = (f, d) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) { return d; } };
function writeJson(f, v) {
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f + ".tmp", JSON.stringify(v, null, 1));
  fs.renameSync(f + ".tmp", f);
}
const active = () => (readJson(ACTIVE, {}).id || 1); // the session saved before rotation is account 1

function move(from, to) {
  fs.mkdirSync(to, { recursive: true });
  for (const n of fs.readdirSync(from)) {
    if (from === SESS && SHARED.has(n)) continue;
    fs.rmSync(path.join(to, n), { recursive: true, force: true });
    fs.renameSync(path.join(from, n), path.join(to, n));
  }
}

function use(id) {
  if (!(id >= 1 && id <= COUNT)) throw new Error("account must be 1-" + COUNT);
  fs.mkdirSync(SESS, { recursive: true });
  const cur = active();
  if (cur !== id) {
    move(SESS, path.join(PARK, String(cur)));
    const src = path.join(PARK, String(id));
    if (fs.existsSync(src)) move(src, SESS);
  }
  writeJson(ACTIVE, { id });
}

const dirOf = (id) => (id === active() ? SESS : path.join(PARK, String(id)));
const hasLogin = (id) => fs.existsSync(path.join(dirOf(id), "cookies.json"));
const ledger = () => Object.assign({ load: {}, restUntil: {}, runs: [] }, readJson(LEDGER, {}));

function save(l) {
  l.runs = l.runs.slice(-200);
  writeJson(LEDGER, l);
}

// Which accounts take part in this run, and how ("solo" = one takes all, "split" = the pair shares).
function plan(l, runId, count, opts) {
  const o = opts || {};
  const rnd = o.random || Math.random;
  const now = o.now || Date.now();
  const ok = (id) => (o.hasLogin || hasLogin)(id) && !(l.restUntil[id] > now);
  const load = (id) => l.load[id] || 0;
  const last = l.runs[l.runs.length - 1];
  let p = 0;
  if (last) p = last.runId === runId ? last.pair : 1 - last.pair; // pass 2 of a run keeps its pair
  if (!PAIRS[p].some(ok)) p = 1 - p;
  const ids = PAIRS[p].filter(ok).sort((a, b) => load(a) - load(b) || a - b);
  let mode = o.mode === "solo" || o.mode === "split" ? o.mode : (count <= 8 || rnd() < 0.4 ? "solo" : "split");
  if (ids.length < 2 || count < 2) mode = "solo";
  return { pair: p, mode, ids };
}

// Scene positions (0-based) for each leg.
function shares(p, count, random) {
  const all = [...Array(count).keys()];
  if (!p.ids.length) return [];
  if (p.mode === "solo") return [{ id: p.ids[0], idx: all }];
  const jitter = Math.floor((random || Math.random)() * 3); // the less used account takes 0-2 more
  const first = Math.min(count - 1, Math.ceil(count / 2) + jitter);
  return [{ id: p.ids[0], idx: all.slice(0, first) }, { id: p.ids[1], idx: all.slice(first) }];
}

module.exports = { SESS, COUNT, PAIRS, REST_MS, use, active, hasLogin, ledger, save, plan, shares };

if (require.main === module) {
  const [cmd, arg] = process.argv.slice(2);
  if (cmd === "use") { use(parseInt(arg, 10)); console.log("Flow account " + arg + " is now active"); }
  else {
    const l = ledger();
    for (let i = 1; i <= COUNT; i++) console.log("account " + i + (i === active() ? " (active)" : "") + ": login " + (hasLogin(i) ? "saved" : "MISSING") + ", images " + (l.load[i] || 0) + (l.restUntil[i] > Date.now() ? ", resting until " + new Date(l.restUntil[i]).toISOString() : ""));
  }
}
