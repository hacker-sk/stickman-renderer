"use strict";
// Loud, detailed problem reports for the Flow direct engine (Hindi Shorts on Flow Cloud). Loaded by direct_wait_fix.js (one require), so it
// runs in every batch process and in the Camoufox host. Like direct_wait_fix.js and flow_guard.js it changes run_flow_direct.js IN MEMORY only.
//
// What it adds (2026-12-17). Every problem prints ONE clearly marked block in the log (a red ::error:: or yellow ::warning:: line on the run page,
// then a "FLOW PROBLEM" block with the details), and the same record is saved for later debugging:
//   long_debug/flow_errors.jsonl     one json line per problem (time, kind, details, page address, page text, network mode, settings)
//   long_debug/flow_problems.md      the same as a table, rewritten after every problem
//   long_debug/errors/<time>-<kind>.png / .txt   screenshot and page text taken at that moment (a NEW file per problem, never overwritten)
// All of long_debug/ is in the "flow-debug" artifact of the Flow Cloud job.
// Problems reported:
//   UNUSUAL ACTIVITY BLOCK        every time Flow shows "We noticed some unusual activity" (flow_guard.js still counts them and stops the run after 3 in a row)
//   BLOCKED FOR GOOD              the batch ended still blocked after its in-session retries
//   NOT SIGNED IN                 Flow is signed out (login expired)
//   FLOW PROJECT NOT OPENED, FLOW SETTINGS WRONG, PROMPT BOX NOT FOUND, PROMPT SUBMIT FAILED, UNEXPECTED ERROR   the fatal errors that end a batch
//   SCENE WITHOUT IMAGE           a prompt that gave no usable picture after its second try (with what was seen: sizes, ratio, rejected or not)
// Safety: a report never stops or slows the engine by more than ~20 s, any failure inside it is only a warning, and the page address is cut to
// host + path, e-mail addresses and long tokens are removed from the page text. Each edit of run_flow_direct.js is applied on its own and only when its
// anchor is found exactly once; the lines flow_guard.js and direct_wait_fix.js depend on are not touched.
// 2026-12-19: the anchor of the last edit follows run_flow_direct.js (the crash handler is async now: it writes the ledger verdict after this report).
const fs = require("fs");
const path = require("path");
const Module = require("module");

const DBG = path.join(__dirname, "long_debug");
const LOG = path.join(DBG, "flow_errors.jsonl");
const MD = path.join(DBG, "flow_problems.md");
const SHOTS = path.join(DBG, "errors");
const TARGET = path.resolve(__dirname, "run_flow_direct.js");

const clean = (s, n) => String(s == null ? "" : s)
  .replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, "[email]")
  .replace(/[A-Za-z0-9_-]{40,}/g, "[redacted]")
  .replace(/\s+/g, " ").trim().slice(0, n || 300);
const redactText = (s, n) => String(s == null ? "" : s)
  .replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, "[email]")
  .replace(/[A-Za-z0-9_-]{40,}/g, "[redacted]")
  .slice(0, n || 4000);
const ann = (s) => String(s).replace(/%/g, "%25").replace(/\r/g, "%0D").replace(/\n/g, "%0A").slice(0, 500);
const within = (p, ms) => Promise.race([Promise.resolve(p).catch(() => undefined), new Promise((r) => setTimeout(() => r(undefined), ms))]);
const slug = (s) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 40);

const ADVICE = {
  "UNUSUAL ACTIVITY BLOCK": [
    "Google Flow says it noticed unusual activity: the session or the IP was flagged as automated. This is Flow's decision, not a bug of the scripts.",
    "Check in this block: the network line (phone proxy on or off), images_saved_in_batch (how many pictures were made before the block), seconds_since_typing_started and block_retries_used.",
    "What the run does: waits 4-8 minutes on the same Flow page and retries; after 3 blocks in a row the long video stops the whole run, Shorts wait 15-25 minutes and go on; the other image providers make what is missing.",
    "Ideas for later: slower pace (flow_cloud delay_min / delay_max, pause_min / pause_max), network 'phone' instead of 'direct' (or the other way round), a fresh login with 'Flow Cloud Login Refresh', no other Flow use of the same account at the same time.",
  ],
  "BLOCKED FOR GOOD - batch stopped": [
    "Flow stayed blocked after every in-session retry, so the prompts listed under missing_prompts were not made in this batch.",
    "The runner may try the batch again (extra attempts) and pass 2 tries the missing scenes in a fresh browser; whatever is still missing is made by the other image providers. See the UNUSUAL ACTIVITY BLOCK reports above for the details of each block.",
  ],
  "NOT SIGNED IN": [
    "Flow shows a sign-in page: the saved Google session (cookies from the flow-cloud-session cache) is dead or expired.",
    "Fix: run the 'Flow Cloud Login Refresh' workflow once, then run again. Until then every batch fails the same way (the runner stops after 2 failed batches in a row).",
    "If the page text above mentions 'verify it's you', a captcha or unusual traffic, Google challenged the login from this IP: look at the network line (phone proxy on or off).",
  ],
  "FLOW PROJECT NOT OPENED": [
    "Flow's home page loaded but no project could be opened or created. Flow's start page layout may have changed (project_rotation.js, openProjectFromHome in run_flow_direct.js).",
    "See the screenshot and the page text saved for this problem; FLOW_PROJECT_URL or flowProjectName in config.json can force a project.",
  ],
  "FLOW SETTINGS WRONG": [
    "The model / ratio chip of Flow did not match what the package asked for, so NOTHING was submitted (this protects against wrong pictures).",
    "Compare flow_cloud.model and flow_cloud.aspect in the package with the names Flow shows now; the screenshots debug/02b-settings-*.png of the batch show the menu.",
  ],
  "PROMPT BOX NOT FOUND": [
    "Flow's prompt box could not be found on the page. Usual causes: Flow changed its layout, a welcome tour / promo banner or the agent side panel covers the box, or the session was signed out (see page address and page text).",
    "Open the screenshot saved for this problem: it shows what the page looked like at that moment.",
  ],
  "PROMPT SUBMIT FAILED": [
    "The prompt was typed but Flow did not take it (the text stayed in the box after the send button and Enter, or 3 sends failed in a row).",
    "Check the screenshot: a disabled send button, a modal on top, or a Flow error banner are the usual reasons.",
  ],
  "SCENE WITHOUT IMAGE": [
    "Flow gave no usable picture for this scene after two tries (failed, timed out, or the picture was rejected: a repeat of a saved picture, a picture that belongs to another prompt, or - for the long video - the wrong ratio / too small).",
    "'candidates' lists what was seen. Rejected pictures are in the flow-debug artifact (downloads/rejected). The make job makes this scene with the other image providers.",
  ],
  "UNEXPECTED ERROR": [
    "Not one of the known problems. The error and the first stack lines are above; the page address, page text and screenshot saved for this problem show the state of Flow at that moment.",
  ],
};

function envInfo() {
  const proxy = String(process.env.FLOW_PROXY || "").trim();
  return {
    run: process.env.GITHUB_RUN_ID ? process.env.GITHUB_RUN_ID + "/" + (process.env.GITHUB_RUN_ATTEMPT || "1") : "local",
    browser: process.env.FLOW_BROWSER || "chromium",
    network: proxy ? "phone proxy ON (FLOW_PROXY is set)" : "no proxy (GitHub VM network)",
    model: process.env.FLOW_MODEL || "",
    aspect: process.env.FLOW_ASPECT || "",
    type_mode: process.env.FLOW_TYPE_MODE || "",
    delay_s: (process.env.FLOW_DELAY_MIN || "") + "-" + (process.env.FLOW_DELAY_MAX || ""),
    prompts_file: process.env.PROMPTS_FILE || "",
    batch_budget_min: process.env.FLOW_MAX_WAIT_MIN || "",
  };
}

function classify(msg) {
  if (/AUTH FAILED/.test(msg)) return "NOT SIGNED IN";
  if (/PROJECT NOT OPENED/.test(msg)) return "FLOW PROJECT NOT OPENED";
  if (/SETTINGS (MISMATCH|UNVERIFIED)/.test(msg)) return "FLOW SETTINGS WRONG";
  if (/PROMPT BOX NOT FOUND/.test(msg)) return "PROMPT BOX NOT FOUND";
  if (/SUBMIT FAILED/.test(msg)) return "PROMPT SUBMIT FAILED";
  return "UNEXPECTED ERROR";
}

// Looks at the page address and text for the usual signs of what is really wrong.
function hintsFor(url, raw) {
  const h = [];
  const u = String(url || "");
  const t = String(raw || "");
  if (/accounts\.google\.com/.test(u)) h.push("the page is a Google sign-in page: the saved login is dead (login problem)");
  if (/verify it'?s you|not a robot|captcha|unusual traffic|suspicious/i.test(t)) h.push("Google is asking to verify the user or shows a captcha / unusual-traffic notice: the IP or the session is flagged");
  if (/noticed some unusual activity/i.test(t)) h.push("Flow's 'unusual activity' notice is on the page");
  if (/something went wrong|try again later|temporarily unavailable/i.test(t)) h.push("Flow shows a general error / 'try again later' message");
  if (/\bsign in\b/i.test(t.slice(0, 300)) && !/Projects|Quick Flows/i.test(t)) h.push("the page text starts with 'Sign in' and shows no Flow content: probably signed out");
  return h;
}

async function capture(page, rec, kind, t) {
  try { if (typeof page.isClosed === "function" && page.isClosed()) { rec.page_note = "the Flow page was already closed"; return; } } catch (e) {}
  try { const u = new URL(page.url()); rec.page_url = u.host + u.pathname; } catch (e) { try { rec.page_url = clean(page.url(), 200); } catch (e2) {} }
  rec.page_title = clean(await within(page.title(), 3000), 120);
  const raw = await within(page.locator("body").innerText({ timeout: 4000 }), 6000);
  const base = t.replace(/[:.]/g, "-") + "-" + slug(kind);
  try { fs.mkdirSync(SHOTS, { recursive: true }); } catch (e) {}
  if (raw) {
    rec.page_text = clean(raw, 500);
    try { fs.writeFileSync(path.join(SHOTS, base + ".txt"), redactText(raw, 4000)); rec.text_file = "long_debug/errors/" + base + ".txt"; } catch (e) {}
  }
  const shot = path.join(SHOTS, base + ".png");
  const ok = await within(page.screenshot({ path: shot, timeout: 8000 }).then(() => true), 10000);
  if (ok) rec.screenshot = "long_debug/errors/" + base + ".png";
  const h = hintsFor(rec.page_url, raw);
  if (h.length) rec.likely_cause = h;
}

function readLog() {
  try { return fs.readFileSync(LOG, "utf8").split("\n").filter(Boolean).map((l) => { try { return JSON.parse(l); } catch (e) { return null; } }).filter(Boolean); } catch (e) { return []; }
}
function counts(rows) {
  const c = {};
  rows.forEach((r) => { c[r.kind] = (c[r.kind] || 0) + 1; });
  return Object.keys(c).map((k) => k + " x" + c[k]).join(", ");
}
function writeMd() {
  const rows = readLog();
  const L = ["# Flow Cloud problems of this run", "", rows.length + " problem(s): " + (counts(rows) || "none"), "", "| # | time (UTC) | kind | scene / prompt | detail | screenshot |", "|---|---|---|---|---|---|"];
  rows.forEach((r, i) => {
    const inf = r.info || {};
    const where = (inf.scene && inf.scene !== "-" ? "scene " + inf.scene + ", " : "") + (inf.prompt ? "prompt " + inf.prompt : "");
    const detail = (inf.error || inf.last_result || inf.missing_prompts || (r.likely_cause || []).join("; ") || "").toString().replace(/\|/g, "/").slice(0, 160);
    L.push("| " + (i + 1) + " | " + String(r.t).replace("T", " ").slice(0, 19) + " | " + r.kind + " | " + where + " | " + detail + " | " + (r.screenshot || "") + " |");
  });
  try { fs.mkdirSync(DBG, { recursive: true }); fs.writeFileSync(MD, L.join("\n") + "\n"); } catch (e) {}
}

function print(rec, n) {
  const brief = Object.keys(rec.info).slice(0, 6).map((k) => k + "=" + rec.info[k]).join(" | ");
  console.log("::" + rec.level + " title=Flow Cloud - " + rec.kind.replace(/[,:]/g, " ") + "::" + ann(brief || rec.kind));
  const L = [];
  L.push("################ FLOW PROBLEM #" + n + " (this process): " + rec.kind + " ################");
  L.push("time: " + rec.t + " | level: " + rec.level);
  Object.keys(rec.info).forEach((k) => L.push(k + ": " + rec.info[k]));
  if (rec.page_url) L.push("page: " + rec.page_url + (rec.page_title ? " | title: " + rec.page_title : ""));
  if (rec.page_note) L.push("page: " + rec.page_note);
  if (rec.page_text) L.push("page text (first 500 chars): " + rec.page_text);
  if (rec.likely_cause) rec.likely_cause.forEach((x) => L.push("LIKELY CAUSE: " + x));
  if (rec.screenshot) L.push("screenshot: " + rec.screenshot + " (flow-debug artifact)");
  if (rec.text_file) L.push("page text file: " + rec.text_file);
  const e = rec.env;
  L.push("settings: run " + e.run + " | browser " + e.browser + " | network: " + e.network + " | model " + e.model + " | ratio " + e.aspect + " | type mode " + e.type_mode + " | delay " + e.delay_s + " s | prompts file " + e.prompts_file + " | batch budget " + e.batch_budget_min + " min");
  (ADVICE[rec.kind] || []).forEach((x) => L.push("WHAT IT MEANS: " + x));
  L.push("saved in: long_debug/flow_errors.jsonl and long_debug/flow_problems.md");
  L.push("################################################################");
  console.log(L.join("\n"));
}

let seq = 0;
async function report(kind, info, opts) {
  try {
    opts = opts || {};
    info = Object.assign({}, info || {});
    seq += 1;
    if (opts.images_saved !== undefined) info.images_saved_in_batch = opts.images_saved;
    if (opts.prompts_total !== undefined) info.prompts_in_batch = opts.prompts_total;
    const t = new Date().toISOString();
    const rec = { t, kind, level: opts.level === "warning" ? "warning" : "error", pid: process.pid, info: {}, env: envInfo() };
    Object.keys(info).forEach((k) => { rec.info[k] = clean(info[k], 600); });
    if (opts.page && !opts.noPage) await capture(opts.page, rec, kind, t);
    print(rec, seq);
    try { fs.mkdirSync(DBG, { recursive: true }); fs.appendFileSync(LOG, JSON.stringify(rec) + "\n"); writeMd(); }
    catch (e) { console.log("::warning::direct_error_log.js: could not save the problem record: " + String(e && e.message).slice(0, 120)); }
  } catch (e) {
    console.log("::warning::direct_error_log.js: the problem report itself failed: " + String(e && e.message).slice(0, 120));
  }
}

async function fatal(e, opts) {
  const msg = String((e && e.message) || e);
  const stack = String((e && e.stack) || "").split("\n").slice(1, 5).map((s) => s.trim()).join(" <- ");
  await report(classify(msg), { error: msg, where: stack }, Object.assign({ level: "error" }, opts || {}));
}

function summaryLine() {
  const rows = readLog();
  console.log(rows.length
    ? "FLOW PROBLEMS OF THIS RUN SO FAR: " + rows.length + " -> " + counts(rows) + " (details: long_debug/flow_errors.jsonl and flow_problems.md, screenshots in long_debug/errors/, all in the flow-debug artifact)"
    : "FLOW PROBLEMS OF THIS RUN SO FAR: none");
}

globalThis.__flowReport = report;
globalThis.__flowFatal = fatal;
globalThis.__flowSummary = summaryLine;

// Edits of run_flow_direct.js, each applied on its own and only when its anchor is found exactly once.
const PATCHES = [
  {
    name: "report every unusual-activity block",
    from: "console.log(\"::warning::Flow shows 'We noticed some unusual activity' at prompt \" + (i + 1));",
    to: "console.log(\"::warning::Flow shows 'We noticed some unusual activity' at prompt \" + (i + 1));\n" +
      "      await globalThis.__flowReport(\"UNUSUAL ACTIVITY BLOCK\", { prompt: (i + 1) + \" of \" + prompts.length, scene: SCENE_IDS.length ? SCENE_IDS[i] : \"-\", attempt_of_this_prompt: st.attempts, seconds_since_typing_started: Math.round((Date.now() - t0) / 1000), block_retries_used: blockRetriesUsed + \" of \" + BLOCK_RETRIES, seconds_left_in_batch: Math.round(timeLeft() / 1000) }, { level: \"warning\", page: FLOW, images_saved: kept.length, prompts_total: prompts.length });"
  },
  {
    name: "report a batch that ended blocked",
    from: "if (blocked) console.log(\"::warning::Flow was blocked ('unusual activity'). Kept \" + kept.length + \" image(s) of this batch.\");",
    to: "if (blocked) console.log(\"::warning::Flow was blocked ('unusual activity'). Kept \" + kept.length + \" image(s) of this batch.\");\n" +
      "  if (blocked) await globalThis.__flowReport(\"BLOCKED FOR GOOD - batch stopped\", { missing_prompts: missing.join(\",\") || \"none\", saved_in_this_batch: kept.length, block_retries_used: blockRetriesUsed + \" of \" + BLOCK_RETRIES }, { level: \"error\", noPage: true });"
  },
  {
    name: "report a scene that got no image",
    from: "if (i < prompts.length - 1) {",
    to: "if (r !== \"done\") await globalThis.__flowReport(\"SCENE WITHOUT IMAGE\", { prompt: (i + 1) + \" of \" + prompts.length, scene: SCENE_IDS.length ? SCENE_IDS[i] : \"-\", last_result: r, attempts: state[i].attempts, ui_status: state[i].ui_status, candidates: CAND_LOG.filter((x) => x.prompt === i + 1).slice(-3).map((x) => (x.width || \"?\") + \"x\" + (x.height || \"?\") + \" ratio_ok=\" + x.ratio_ok + \" \" + x.bytes + \"B\").join(\"; \") || \"none seen\", prompt_start: String(prompts[i]).slice(0, 120) }, { level: \"warning\", page: FLOW, images_saved: kept.length, prompts_total: prompts.length });\n" +
      "    if (i < prompts.length - 1) {"
  },
  {
    name: "problem count at the end of every batch",
    from: "console.log(\"PROMPT_RESULTS\", JSON.stringify(EVID.results.map((r) => r.index + \":\" + r.state)));",
    to: "console.log(\"PROMPT_RESULTS\", JSON.stringify(EVID.results.map((r) => r.index + \":\" + r.state)));\n  globalThis.__flowSummary();"
  },
  {
    name: "report the fatal error that ends a batch",
    from: "main().catch(async (e) => {\n  console.error(e.message || e);",
    to: "main().catch(async (e) => {\n  console.error(e.message || e);\n  try { await globalThis.__flowFatal(e, { page: FLOW, images_saved: kept.length, prompts_total: prompts.length }); } catch (_) {}"
  }
];

const orig = Module.prototype._compile;
Module.prototype._compile = function (content, filename) {
  try {
    if (filename && path.resolve(filename) === TARGET) {
      let s = content.replace(/\r\n/g, "\n");
      const done = [];
      for (const p of PATCHES) {
        const n = s.split(p.from).length - 1;
        if (n !== 1) {
          console.log("::warning::direct_error_log.js: '" + p.name + "' anchor found " + n + " time(s) in run_flow_direct.js (expected 1) - this part of the loud problem log is skipped, the engine is not affected. run_flow_direct.js changed; direct_error_log.js needs an update.");
          continue;
        }
        s = s.replace(p.from, () => p.to);
        done.push(p.name);
      }
      content = s;
      console.log("direct_error_log.js: " + done.length + " of " + PATCHES.length + " loud problem reports installed in run_flow_direct.js");
    }
  } catch (e) {
    console.log("::warning::direct_error_log.js: not applied (" + String(e && e.message).slice(0, 120) + ")");
  }
  return orig.call(this, content, filename);
};
