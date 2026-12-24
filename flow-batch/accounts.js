// 4 Flow accounts: storage, rotation and ledger. CLI: node accounts.js use <n> | status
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

// A private COPY of an account's session for its own browser folder; checkin copies it back. The stored one is never removed first.
function copyEntries(from, to) {
  fs.mkdirSync(to, { recursive: true });
  for (const n of fs.readdirSync(from)) {
    if (SHARED.has(n)) continue;
    fs.rmSync(path.join(to, n), { recursive: true, force: true });
    fs.cpSync(path.join(from, n), path.join(to, n), { recursive: true });
  }
}
function checkout(id, to) { fs.rmSync(to, { recursive: true, force: true }); copyEntries(dirOf(id), to); }
function checkin(id, from) { if (fs.existsSync(path.join(from, "cookies.json"))) copyEntries(from, dirOf(id)); }

const ledger = () => Object.assign({ load: {}, runs: [] }, readJson(LEDGER, {}));

function save(l) {
  l.runs = l.runs.slice(-200);
  writeJson(LEDGER, l);
}

// The pair that works in this run. Runs alternate 1+2 and 3+4; pass 2 of a run keeps its pair.
function pickPair(l, runId, has) {
  const ok = has || hasLogin;
  const last = l.runs[l.runs.length - 1];
  let p = 0;
  if (last) p = last.runId === runId ? last.pair : 1 - last.pair;
  if (!PAIRS[p].some(ok)) p = 1 - p;
  return { pair: p, ids: PAIRS[p].filter(ok) };
}

// Random batch sizes, like run_shorts_cloud.js (the last one is not smaller than the minimum when that can be avoided).
function batchSizes(count, min, max, random) {
  const rnd = random || Math.random;
  const out = [];
  for (let left = count; left > 0;) {
    let n = min + Math.floor(rnd() * (max - min + 1));
    if (n >= left) n = left;
    else if (left - n < min) n = left <= max ? left : Math.max(min, left - min);
    out.push(n);
    left -= n;
  }
  return out;
}

// ONE batch: shared by both accounts, or given wholly to one while the other rests for this batch.
// The same account never takes two whole batches in a row.
function splitBatch(idx, ids, load, lastSolo, opts) {
  const o = opts || {};
  const rnd = o.random || Math.random;
  if (!ids.length) return [];
  if (ids.length === 1) return [{ id: ids[0], idx }];
  const share = idx.length > 1 && o.mode !== "solo" && (o.mode === "split" || rnd() < 0.5);
  const order = ids.slice().sort((a, b) => (load[a] || 0) - (load[b] || 0) || rnd() - 0.5);
  if (!share) {
    const pool = order.filter((id) => id !== lastSolo);
    return [{ id: pool.length > 1 && rnd() < 0.3 ? pool[1] : pool[0], idx }];
  }
  const cut = 1 + Math.floor(rnd() * (idx.length - 1));
  const big = Math.max(cut, idx.length - cut); // the less used account gets the bigger part
  return [{ id: order[0], idx: idx.slice(0, big) }, { id: order[1], idx: idx.slice(big) }];
}

module.exports = { SESS, COUNT, PAIRS, use, active, hasLogin, checkout, checkin, ledger, save, pickPair, batchSizes, splitBatch };

if (require.main === module) {
  const [cmd, arg] = process.argv.slice(2);
  if (cmd === "use") { use(parseInt(arg, 10)); console.log("Flow account " + arg + " is now active"); }
  else {
    const l = ledger();
    for (let i = 1; i <= COUNT; i++) console.log("account " + i + (i === active() ? " (active)" : "") + ": login " + (hasLogin(i) ? "saved" : "MISSING") + ", images " + (l.load[i] || 0));
  }
}
