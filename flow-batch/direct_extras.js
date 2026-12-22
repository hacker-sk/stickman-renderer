"use strict";
// Loaded by direct_wait_fix.js (one require), so it works the same in pass 1 and pass 2 of the Shorts Flow Cloud job.
// 1. Error screenshot: a second, patient try when a problem is reported (the report's own 8 s try can fail without saying why).
//    Saved as long_debug/errors/<time>-shot.png plus .html; a failure is written to the log. Never stops a run.
// 2. Fallback project: the start page fallback first uses the project in use (session/project.json, which project_rotation.js
//    updates whenever it creates a project), then flowProjectUrl of config.json as before.
const fs = require("fs");
const path = require("path");
const Module = require("module");

const SHOTS = path.join(__dirname, "long_debug", "errors");
const STATE = path.join(__dirname, "session", "project.json");
const TARGET = path.resolve(__dirname, "run_flow_direct.js");
const short = (e) => String((e && e.message) || e).split("\n")[0].slice(0, 200);
const within = (p, ms) => Promise.race([p, new Promise((_, no) => { const t = setTimeout(() => no(new Error("no answer in " + ms + " ms")), ms); if (t.unref) t.unref(); })]);

async function shot(page) {
  if (!page) return;
  try {
    if (page.isClosed && page.isClosed()) { console.log("::warning::error screenshot: the Flow page is already closed"); return; }
    fs.mkdirSync(SHOTS, { recursive: true });
    const base = path.join(SHOTS, new Date().toISOString().replace(/[:.]/g, "-") + "-shot");
    try { fs.writeFileSync(base + ".html", await within(page.content(), 10000)); } catch (e) { console.log("::warning::error page HTML not saved: " + short(e)); }
    for (let n = 1; n <= 2; n++) {
      try {
        await within(page.bringToFront(), 5000);
        await page.screenshot({ path: base + ".png", timeout: 20000 });
        console.log("Error screenshot saved: long_debug/errors/" + path.basename(base) + ".png");
        return;
      } catch (e) { console.log("::warning::error screenshot try " + n + " of 2 failed: " + short(e)); }
    }
  } catch (e) { console.log("::warning::error screenshot failed: " + short(e)); }
}

const report = globalThis.__flowReport;
if (report) globalThis.__flowReport = async (kind, info, opts) => { if (opts && opts.page && !opts.noPage) await shot(opts.page); return report(kind, info, opts); };
const fatal = globalThis.__flowFatal;
if (fatal) globalThis.__flowFatal = async (e, opts) => { if (opts && opts.page) await shot(opts.page); return fatal(e, opts); };

globalThis.__latestProjectUrl = () => {
  try {
    const u = String(JSON.parse(fs.readFileSync(STATE, "utf8")).url || "");
    return /\/project\/[0-9a-zA-Z-]{8,}/.test(u) ? u : "";
  } catch (e) { return ""; }
};

const ANCHOR = 'const direct = (process.env.FLOW_PROJECT_URL || cfg.flowProjectUrl || "").trim();';
const ADD = 'const latest = process.env.FLOW_PROJECT_URL ? "" : globalThis.__latestProjectUrl();\n' +
  '    if (latest) { await flow.goto(latest, { waitUntil: "domcontentloaded" }).catch(() => {}); for (let k = 0; k < 10 && !onProjectUrl(); k++) await flow.waitForTimeout(1500); if (onProjectUrl()) return; }\n    ';

const orig = Module.prototype._compile;
Module.prototype._compile = function (content, filename) {
  if (filename && path.resolve(filename) === TARGET) {
    if (content.split(ANCHOR).length === 2) {
      content = content.replace(ANCHOR, () => ADD + ANCHOR);
      console.log("direct_extras.js: latest-project fallback installed");
    } else console.log("::warning::direct_extras.js: anchor not found in run_flow_direct.js - latest-project fallback is off");
  }
  return orig.call(this, content, filename);
};
