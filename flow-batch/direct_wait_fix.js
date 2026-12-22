"use strict";
// Preload for run_flow_direct.js, used ONLY by the Shorts Flow Cloud runner (run_shorts_cloud.js). The long landscape video does not load it,
// so its engine stays exactly as it is. Like the run_*_cloud.js wrappers it changes the source IN MEMORY; run_flow_direct.js itself is not touched.
//
// The problem it fixes (2026-12-15 review): run_flow_direct.js starts the clock for "wait for the image" (FLOW_PROMPT_WAIT_SECONDS, 7 minutes)
// BEFORE it types the prompt. A long Shorts prompt (1500-3500 characters) takes 4-9 minutes to type key by key (about 0.16 s per character), so
// the wait was already over when the prompt was sent: the prompt counted as a timeout, was typed and sent a SECOND time, and the first image was
// thrown away. Here:
//   - the wait for the image starts when the prompt has been SENT (also the look at the gallery after 25 s);
//   - the time-budget checks (no new prompt in the last 4 minutes, no retry, no block retry) also count the time the typing needs, so a prompt is
//     never started that cannot be typed and finished inside the batch time.
// All edits are applied together or not at all: when run_flow_direct.js has changed and an anchor is not found exactly once, nothing is changed,
// a warning is printed and the engine runs as it is.
const Module = require("module");
const path = require("path");
require("./flow_guard"); // stop after repeated blocks + placeholder image filter
// 2026-12-17: loud, detailed problem reports (unusual activity, not signed in, prompt box, settings, scenes without image). Never stops a run.
try { require("./direct_error_log"); } catch (e) { console.log("::warning::direct_error_log.js not loaded (" + String(e && e.message).slice(0, 120) + ") - the detailed problem reports are off, the run is not affected"); }
try { require("./direct_extras"); } catch (e) { console.log("::warning::direct_extras.js not loaded (" + String(e && e.message).slice(0, 120) + ")"); }

const TARGET = path.resolve(__dirname, "run_flow_direct.js");
const EDITS = [
  {
    name: "typing time estimate",
    from: "const timeLeft = () => SCRIPT_START + BUDGET_MS - Date.now();",
    to: "const timeLeft = () => SCRIPT_START + BUDGET_MS - Date.now();\nconst typeEstMs = (t) => (TYPE_MODE === \"paste\" ? 0 : ((TYPE_MODE === \"type\" || String(t).length < 60) ? String(t).length : 45) * 160);"
  },
  {
    name: "image wait starts when the prompt is sent",
    from: "const until = Math.min(t0 + PROMPT_WAIT_MS, SCRIPT_START + BUDGET_MS);",
    to: "const tSent = Date.now(); // the wait for the image starts when the prompt is SENT (typing a long prompt takes minutes)\n    const until = Math.min(tSent + PROMPT_WAIT_MS, SCRIPT_START + BUDGET_MS);"
  },
  {
    name: "gallery look counted from the send",
    from: "if (!c.cands.length && Date.now() - t0 > 25000 && Date.now() - lastDom > 8000) {",
    to: "if (!c.cands.length && Date.now() - tSent > 25000 && Date.now() - lastDom > 8000) {"
  },
  {
    name: "no new prompt without room to type it",
    from: "if (timeLeft() < 4 * 60000) { console.log(\"::warning::Time budget used up",
    to: "if (timeLeft() < 4 * 60000 + typeEstMs(prompts[i])) { console.log(\"::warning::Time budget used up"
  },
  {
    name: "second try only with room to type it",
    from: "state[i].attempts < 2 && timeLeft() > 8 * 60000)",
    to: "state[i].attempts < 2 && timeLeft() > 8 * 60000 + typeEstMs(prompts[i]))"
  },
  {
    name: "block retry only with room to type it",
    from: "if (waitMs + 150000 > timeLeft()) {",
    to: "if (waitMs + 150000 + typeEstMs(prompts[i]) > timeLeft()) {"
  }
];

const orig = Module.prototype._compile;
Module.prototype._compile = function (content, filename) {
  try {
    if (filename && path.resolve(filename) === TARGET) {
      const bad = [];
      for (const e of EDITS) {
        const n = content.split(e.from).length - 1;
        if (n !== 1) bad.push(e.name + " (" + n + ")");
      }
      if (bad.length) {
        console.log("::warning::direct_wait_fix.js: anchor not found exactly once in run_flow_direct.js for: " + bad.join(", ") + " - no change made, the engine runs as it is. run_flow_direct.js changed; this preload needs an update.");
      } else {
        let s = content;
        for (const e of EDITS) s = s.replace(e.from, () => e.to);
        content = s;
        console.log("direct_wait_fix.js: " + EDITS.length + " fixes applied to run_flow_direct.js (the wait for an image starts when the prompt is sent; typing time is kept in the budget checks)");
      }
    }
  } catch (e) {
    console.log("::warning::direct_wait_fix.js: not applied (" + String(e && e.message).slice(0, 120) + ")");
  }
  return orig.call(this, content, filename);
};
