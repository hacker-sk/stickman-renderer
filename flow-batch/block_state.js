"use strict";
// "unusual activity" blocks in a row, shared by every process of one workflow run (used by flow_guard.js and run_shorts_cloud.js).
// Default (long landscape video): LIMIT blocks in a row stop the whole run.
// FLOW_BLOCK_MODE=cooldown (Shorts, pass 1 and pass 2): no stop; a random FLOW_BLOCK_COOLDOWN (15-25) minute wait, then the count starts again.
// FLOW_BLOCK_HANDOFF=1 (rotate.js, one folder and so one count per account): no wait inside the batch; the batch ends at the block and
// rotate.js keeps this account waiting while the other one generates.
const fs = require("fs");
const path = require("path");

const STATE = path.join(__dirname, "long_debug", "block_streak.json");
const LIMIT = Math.max(1, parseInt(process.env.FLOW_BLOCK_STOP || "3", 10) || 3);
const RUN = process.env.GITHUB_RUN_ID ? process.env.GITHUB_RUN_ID + "-" + (process.env.GITHUB_RUN_ATTEMPT || "1") : "local";
const cooldownMode = () => process.env.FLOW_BLOCK_MODE === "cooldown";

function read() {
  try {
    const s = JSON.parse(fs.readFileSync(STATE, "utf8"));
    if (s.run === RUN && (RUN !== "local" || Date.now() - s.at < 6 * 3600000)) return s;
  } catch (e) {}
  return { run: RUN, streak: 0 };
}
function write(change) {
  try { fs.mkdirSync(path.dirname(STATE), { recursive: true }); fs.writeFileSync(STATE, JSON.stringify(Object.assign(read(), change, { run: RUN, at: Date.now() }))); }
  catch (e) { console.log("::warning::block_state.js: could not write the block count: " + e.message); }
}
const stopped = () => !cooldownMode() && read().streak >= LIMIT;
function hit() {
  const n = read().streak + 1;
  write({ streak: n });
  console.log("::warning::'unusual activity' " + n + " of " + LIMIT + " in a row");
  if (n >= LIMIT) console.log(cooldownMode()
    ? "::warning::" + LIMIT + " blocks in a row: cooling down for 15-25 min, then going on with the remaining tries."
    : "::error::" + LIMIT + " blocks in a row: stopping the whole run. The images made so far are kept.");
}
function saved() { const s = read().streak; if (s > 0 && (s < LIMIT || cooldownMode())) write({ streak: 0 }); }

// Shorts only. null = no cooldown due. room=false = the step (FLOW_STEP_DEADLINE) has no time left for it (the count stays).
function takeCooldown() {
  if (!cooldownMode()) return null;
  if (process.env.FLOW_BLOCK_HANDOFF === "1") return { ms: 0, room: false };
  if (read().streak < LIMIT) return null;
  const m = String(process.env.FLOW_BLOCK_COOLDOWN || "15-25").split("-").map(Number);
  const lo = m[0] > 0 ? m[0] : 15, hi = m[1] >= lo ? m[1] : lo;
  const ms = Math.round((lo + Math.random() * (hi - lo)) * 60000);
  const end = Number(process.env.FLOW_STEP_DEADLINE) || 0;
  if (end && Date.now() + ms + 10 * 60000 > end) return { ms, room: false };
  write({ streak: 0, cooled: (read().cooled || []).concat({ at: Date.now(), ms }) });
  console.log("::warning::Block cooldown: waiting " + Math.round(ms / 6000) / 10 + " min before the next try");
  return { ms, room: true };
}
// Cooldown time that started after ts (the runner gives a batch that much longer before it kills it).
const cooledSince = (ts) => (read().cooled || []).reduce((a, c) => a + (c.at >= ts ? c.ms : 0), 0);
const streak = () => read().streak;

module.exports = { stopped, hit, saved, takeCooldown, cooledSince, streak };
