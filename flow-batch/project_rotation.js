// Flow PROJECT handling. One counter and one project link for ALL workflows that use Flow (flow-batch.yml, long_landscape.yml, shorts.yml):
// both live in flow-batch/session/project.json.
//
// Order: login (run_flow.js) -> saved project (project.json) -> a NEW project created by this file.
// A new project is created when no project opens (no saved project, or it is dead) and the Flow start page shows "New project".
// First-visit consent pop-ups and changelog pop-ups are clicked away first (dismissWelcome / dismissDialogs).
//
// Rotation: every 4-5 Flow runs a brand-new Flow PROJECT is created and used for the next runs.
//   - A run is counted ONCE per GitHub run id.
//   - state: { base, url, runs, limit, lastRun }. FLOW_PROJECT_EVERY="4-5" changes the range. FLOW_PROJECT_ROTATION=off switches it off.
//   - Later page.goto(...) calls of run_flow.js are redirected to the project in use.
//   - Never throws into the run: a failure only prints a warning.
//
// The redesigned start page has no fixed "New project" button: "Projects" tab, other button names, existing cards and the start prompt are tried.
// Dec 22: a rotation died on one 30 s frame.goto. Now every load uses safeGoto() (3 tries, 90 s, both start page addresses); only a really NEW
// project counts as a rotation (else the current one is kept and the next run tries again); ensureAnyProject() is the one fallback chain so a
// run ends up in SOME project: saved -> "New project" -> previous -> config flowProjectUrl -> existing card -> start prompt.

const fs = require("fs");
const path = require("path");

const SESS_DIR = path.join(__dirname, "session");
const STATE_FILE = path.join(SESS_DIR, "project.json");
const DEBUG_DIR = path.join(__dirname, "debug");
const active = { base: null, url: null };
let handled = false;

function pid(u) {
  const m = /\/project\/([0-9a-zA-Z-]{8,})/.exec(String(u || ""));
  return m ? m[1].toLowerCase() : null;
}
function projectUrl(u) {
  const m = /^(https?:\/\/[^?#]*?\/project\/[0-9a-zA-Z-]+)/.exec(String(u || ""));
  return m ? m[1] : String(u || "");
}
function homeUrl() {
  try { return JSON.parse(fs.readFileSync(path.join(__dirname, "config.json"), "utf8")).flowUrl || "https://labs.google/fx/tools/flow"; }
  catch (e) { return "https://labs.google/fx/tools/flow"; }
}
function everyRange() {
  const m = /^\s*(\d+)\s*(?:-\s*(\d+))?\s*$/.exec(process.env.FLOW_PROJECT_EVERY || "4-5");
  let lo = m ? parseInt(m[1], 10) : 4;
  let hi = m && m[2] ? parseInt(m[2], 10) : lo;
  lo = Math.max(1, lo);
  hi = Math.max(lo, hi);
  return [lo, hi];
}
function pickLimit() {
  const r = everyRange();
  return r[0] + Math.floor(Math.random() * (r[1] - r[0] + 1));
}
function readState() {
  try {
    const j = JSON.parse(fs.readFileSync(STATE_FILE, "utf8"));
    return j && typeof j === "object" ? j : null;
  } catch (e) { return null; }
}
function writeState(s) {
  try {
    fs.mkdirSync(SESS_DIR, { recursive: true });
    fs.writeFileSync(STATE_FILE, JSON.stringify(s));
  } catch (e) { console.log("::warning::Project rotation: state not saved: " + String(e && e.message).slice(0, 100)); }
}
// The saved project did not open (deleted, unreachable, or it belongs to another Google account): forget its link, keep the counters.
function forgetSaved() {
  const s = readState();
  if (s && s.url) { s.url = null; writeState(s); }
}

// A goto of the Flow start page (or of any Flow address without a project) goes to the project in use instead.
function redirect(url) {
  if (!active.url) return url;
  const u = String(url || "");
  if (!/labs\.google|flow\.google/.test(u)) return url;
  if (!pid(u)) return active.url;
  return url;
}
function installRedirect(page) {
  if (page.__projRedirect) return;
  page.__projRedirect = true;
  const prev = page.goto.bind(page);
  page.goto = (u, o) => prev(redirect(u), o);
}

const short = (e) => String((e && e.message) || e).split("\n")[0].slice(0, 160);
const gotoMs = () => Number(process.env.FLOW_ROTATION_GOTO_MS) || 90000;
function startUrls() {
  return [...new Set([homeUrl(), "https://flow.google.com/"])];
}
function configProjectUrl() {
  try { return JSON.parse(fs.readFileSync(path.join(__dirname, "config.json"), "utf8")).flowProjectUrl || ""; }
  catch (e) { return ""; }
}

// Loads the first of `urls` that loads; `tries` rounds. Frame.goto on purpose: no page hooks run. Never throws.
async function safeGoto(page, urls, h, tries) {
  const rounds = tries || 3;
  for (let n = 1; n <= rounds; n++) {
    for (const url of urls) {
      try {
        await page.mainFrame().goto(url, { waitUntil: "domcontentloaded", timeout: gotoMs() });
        return true;
      } catch (e) {
        console.log("::warning::Project rotation: load try " + n + " of " + rounds + " failed for " + url.slice(0, 60) + " (" + short(e) + ")");
      }
    }
    if (n < rounds) await h.pause(4000 * n, 6000 * n);
  }
  return false;
}

// Buttons of pop-up pages / banners that have no dialog role, and the "open Flow" button of a landing page. Never throws.
async function clickByLabel(page, h, source, max) {
  let n = 0;
  for (let i = 0; i < max; i++) {
    const t = await page.evaluate((src) => {
      const RE = new RegExp(src, "i");
      for (const el of document.querySelectorAll('button,[role="button"],a')) {
        const b = el.getBoundingClientRect();
        if (!b.width || !b.height || el.disabled) continue;
        if (el.tagName === "A" && /^#/.test(el.getAttribute("href") || "")) continue;
        const labels = [el.getAttribute("aria-label") || "", el.textContent || ""].map((x) => x.replace(/\s+/g, " ").trim());
        if (!labels.some((x) => RE.test(x))) continue;
        el.scrollIntoView({ block: "center" });
        const r = el.getBoundingClientRect();
        return { x: r.x + r.width / 2, y: r.y + r.height / 2, text: (labels[1] || labels[0]).slice(0, 30) };
      }
      return null;
    }, source).catch(() => null);
    if (!t) break;
    try { await h.moveTo(page, t.x, t.y); await page.mouse.click(t.x, t.y); } catch (e) { break; }
    n++;
    console.log("Project rotation: pressed '" + t.text + "'");
    await page.waitForTimeout(1500).catch(() => {});
  }
  return n;
}
const CLOSE_LABELS = "^(close )?(skip|got it|no thanks|no, thanks|not now|maybe later|dismiss|close)$";
const ENTRY_LABELS = "^(create with (google )?flow|try (google )?flow|try (it )?in flow|open (google )?flow|enter flow|go to flow)\\b";

// Start page loaded and cleared of pop-ups and banners. Never throws.
async function openStartPage(page, h) {
  if (!(await safeGoto(page, startUrls(), h))) return false;
  await h.pause(4000, 7000);
  try {
    await dismissWelcome(page, h);
    await closeBanner(page, h);
    await clickByLabel(page, h, CLOSE_LABELS, 4);
    await clickByLabel(page, h, ENTRY_LABELS, 1);
    await dismissWelcome(page, h);
  } catch (e) {}
  return true;
}

// The "New project" control on Flow's start page: the smallest visible button/link whose label says new/create/start project.
function findNewProject(page) {
  return page.evaluate(() => {
    const MAIN = /new project|create (a )?(new )?project|start (a )?(new )?project|blank project/i;
    const OTHER = /^([a-z0-9]+_[a-z0-9_]* ?|add ?|\+ ?)?(create new|new flow|start creating)$/i;
    let best = null;
    for (const el of document.querySelectorAll('button,[role="button"],a,[tabindex]')) {
      const b = el.getBoundingClientRect();
      if (!b.width || !b.height) continue;
      const t = ((el.getAttribute("aria-label") || "") + " " + (el.textContent || "")).replace(/\s+/g, " ").trim();
      const own = (el.textContent || "").replace(/\s+/g, " ").trim();
      if (t.length > 80) continue;
      const rank = MAIN.test(t) ? 0 : (OTHER.test(own) ? 1 : -1);
      if (rank < 0) continue;
      if (!best || rank < best.rank || (rank === best.rank && t.length < best.len)) best = { el, rank, len: t.length, text: t.slice(0, 40) };
    }
    if (!best) return null;
    best.el.scrollIntoView({ block: "center" }); // the button can sit below the project cards
    const r = best.el.getBoundingClientRect();
    return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height, text: best.text };
  });
}

// The "Projects" tab of the redesigned start page (Quick flows / Projects / Academy): the smallest visible tab, button or link that says
// just "Projects". Its icon name comes first and is glued to the label in the page text ("grid_viewProjects", no space), so both
// "grid_viewProjects" and "grid_view Projects" are accepted. Returns { x, y, w, h, text } or null.
function findProjectsTab(page) {
  return page.evaluate(() => {
    let best = null;
    for (const el of document.querySelectorAll('button,[role="button"],[role="tab"],a,[tabindex]')) {
      const b = el.getBoundingClientRect();
      if (!b.width || !b.height || b.bottom < 0 || b.top > window.innerHeight) continue;
      const t = (el.textContent || "").replace(/\s+/g, " ").trim();
      const a = (el.getAttribute("aria-label") || "").trim();
      if (!((t.length < 30 && /^([a-z_]+ ?)?projects$/i.test(t)) || /^projects$/i.test(a))) continue;
      const area = b.width * b.height;
      if (!best || area < best.area) best = { x: b.x + b.width / 2, y: b.y + b.height / 2, w: b.width, h: b.height, area, text: (t || a).slice(0, 30) };
    }
    return best;
  });
}

// Writes the label of every visible button / link / tab into debug/new-project-labels.txt (for diagnosing a changed start page).
async function dumpLabels(page) {
  try {
    const list = await page.evaluate(() => {
      const out = [];
      for (const el of document.querySelectorAll('button,[role="button"],[role="tab"],[role="link"],a,[tabindex]')) {
        const b = el.getBoundingClientRect();
        if (!b.width || !b.height || b.bottom < 0 || b.top > window.innerHeight) continue;
        const t = ((el.getAttribute("aria-label") || "") + " | " + (el.textContent || "")).replace(/\s+/g, " ").trim();
        out.push(el.tagName.toLowerCase() + " " + Math.round(b.x) + "," + Math.round(b.y) + " " + b.width.toFixed(0) + "x" + b.height.toFixed(0) + " " + t.slice(0, 70));
      }
      return out.slice(0, 120);
    });
    fs.mkdirSync(DEBUG_DIR, { recursive: true });
    fs.writeFileSync(path.join(DEBUG_DIR, "new-project-labels.txt"), String(page.url()) + "\n" + list.join("\n") + "\n");
  } catch (e) {}
}

// Flow's FIRST-VISIT pop-ups and ANY other pop-up that lands on top of the page (consent steps, terms, surveys ...).
// Forward buttons (Next / Continue / Accept / Got it / ...) are pressed when usable; a grey one means "scroll the text to the end";
// else a dismiss button (Skip / Not now / Close ...) is pressed; else Escape. Check boxes are never ticked. Sign out / Delete /
// Cancel / Upgrade ... are never clicked. Same label at most 3 times. The changelog pop-up is left to dismissDialogs().
// Never throws, at most 15 rounds. Returns the number of clicks.
async function dismissWelcome(page, h) {
  let n = 0;
  let idle = 0;
  const pressed = {};
  for (let i = 0; i < 15; i++) {
    const t = await page.evaluate((pressedMap) => {
      const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
      const label = (e) => ((e.getAttribute("aria-label") || "") + " " + (e.textContent || "")).replace(/\s+/g, " ").trim();
      const FWD = /^(next|continue|accept|accept all|agree|i agree|agree and continue|done|got it|get started|save|ok|okay|finish|start|let's go|understood|confirm)$/i;
      const SKIP = /^(skip|not now|no thanks|no, thanks|maybe later|remind me later|later|dismiss|close)$/i;
      const BAD = /sign out|log out|logout|delete|remove|cancel|discard|upgrade|subscribe|purchase|buy |previous|back|changelog/i;
      const usable = (e) => !e.disabled && e.getAttribute("aria-disabled") !== "true";
      const DLG = '[role="dialog"],[role="alertdialog"],dialog[open],[aria-modal="true"]';

      // 1) the known consent pop-up, found by its text (works even when Flow gives the box no dialog role)
      let root = null;
      const leaf = [...document.querySelectorAll("*")].find((e) => !e.children.length && vis(e) &&
        /opt in to marketing emails|opt in to user research|experience and shape ai tools|review our privacy policy|your data and google flow/i.test(e.textContent || ""));
      const okBtn = (e) => FWD.test(label(e)) || SKIP.test(label(e));
      if (leaf) {
        let box = leaf;
        for (let k = 0; k < 10 && box.parentElement; k++) {
          box = box.parentElement;
          if ([...box.querySelectorAll('button,[role="button"]')].filter(vis).some(okBtn)) break;
        }
        root = leaf.closest(DLG) || box;
      }
      // 2) any other visible dialog (not the changelog one, not one with a text field = real work UI)
      if (!root) {
        root = [...document.querySelectorAll(DLG)].find((d) => vis(d) && !/view all changelogs/i.test(d.textContent || "") &&
          !d.querySelector('textarea,input[type="text"],input[type="search"],[contenteditable="true"]')) || null;
      }
      if (!root) return null;

      const btns = [...root.querySelectorAll('button,[role="button"]')].filter(vis)
        .filter((e) => !BAD.test(label(e)) && (pressedMap[label(e).slice(0, 30)] || 0) < 3);
      const pt = (e) => { const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height, text: label(e).slice(0, 30) }; };
      const fwd = btns.filter((e) => FWD.test(label(e)));
      const go = fwd.find(usable);
      if (go) return pt(go);
      // a grey forward button: the text has to be scrolled to its end first
      const grey = fwd.length > 0;
      const skip = btns.find((e) => SKIP.test(label(e)) && usable(e));
      if (skip && !grey) return pt(skip);
      // scroll every scrollable part of the pop-up to its end
      for (const e of [root, ...root.querySelectorAll("*")]) {
        if (e.scrollHeight > e.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(e).overflowY)) e.scrollTop = e.scrollHeight;
      }
      const r = root.getBoundingClientRect();
      return { none: true, cx: r.x + r.width / 2, cy: r.y + r.height / 2 };
    }, pressed).catch(() => null);
    if (!t) break;
    if (t.none) {
      idle++;
      if (idle >= 4) { await page.keyboard.press("Escape").catch(() => {}); console.log("Flow pop-up: nothing usable to press - sent Escape"); break; }
      try {
        await page.mouse.move(t.cx, t.cy);
        for (let k = 0; k < 4; k++) { await page.mouse.wheel(0, 700); await page.waitForTimeout(250); }
      } catch (e) {}
      await page.waitForTimeout(1200).catch(() => {});
      continue;
    }
    idle = 0;
    try {
      if (h && h.moveTo) await h.moveTo(page, t.x + (h.rand ? h.rand(-3, 3) : 0), t.y + (h.rand ? h.rand(-2, 2) : 0), { size: Math.min(t.w, t.h) });
      await page.mouse.click(t.x, t.y);
    } catch (e) { break; }
    n++;
    pressed[t.text] = (pressed[t.text] || 0) + 1;
    console.log("Flow pop-up: pressed '" + t.text + "' (boxes left empty)");
    await page.waitForTimeout(1800).catch(() => {});
  }
  return n;
}

// Flow's "what's new" pop-ups that cover a freshly loaded project. Get started when usable, else the forward arrow, else Escape.
// Never throws, at most 8 clicks.
async function dismissDialogs(page, h) {
  let n = 0;
  let lastWasStart = false;
  await page.waitForTimeout(2500).catch(() => {});
  for (let i = 0; i < 8; i++) {
    const t = await page.evaluate((skipStart) => {
      const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
      const leaf = [...document.querySelectorAll("*")].find((e) => !e.children.length && /view all changelogs/i.test(e.textContent || "") && vis(e));
      if (!leaf) return null;
      let box = leaf;
      for (let k = 0; k < 8 && box.parentElement; k++) { box = box.parentElement; if (/get started/i.test(box.textContent || "")) break; }
      const btns = [...box.querySelectorAll('button,[role="button"]')].filter(vis);
      const label = (e) => ((e.getAttribute("aria-label") || "") + " " + (e.textContent || "")).replace(/\s+/g, " ").trim();
      const pt = (e, what) => { const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, what }; };
      const gs = btns.find((e) => /^get started$/i.test(label(e)));
      if (gs && !skipStart && !gs.disabled && gs.getAttribute("aria-disabled") !== "true") return pt(gs, "get started");
      const next = btns.find((e) => /forward|next|chevron_right|arrow_right/i.test(label(e)));
      if (next) return pt(next, "next");
      if (gs && !gs.disabled) return pt(gs, "get started");
      const other = btns.find((e) => !/changelog|get started|back|previous|arrow_back|close/i.test(label(e)));
      if (other) return pt(other, "other");
      return { esc: true };
    }, lastWasStart).catch(() => null);
    if (!t) break;
    if (t.esc) { await page.keyboard.press("Escape").catch(() => {}); n++; await page.waitForTimeout(900).catch(() => {}); lastWasStart = false; continue; }
    try {
      if (h && h.moveTo) await h.moveTo(page, t.x + (h.rand ? h.rand(-2, 2) : 0), t.y + (h.rand ? h.rand(-2, 2) : 0));
      await page.mouse.click(t.x, t.y);
    } catch (e) { break; }
    n++;
    lastWasStart = t.what === "get started";
    await page.waitForTimeout(1000).catch(() => {});
  }
  if (n) console.log("Flow pop-ups: " + n + " click(s) to close the 'what's new' dialog");
  return n;
}

// Waits up to `sec` seconds for a /project/<id> address that differs from oldId. Returns the id or null.
async function waitForProjectId(page, oldId, sec) {
  for (let i = 0; i < sec; i++) {
    const cur = pid(page.url());
    if (cur && cur !== oldId) return cur;
    await page.waitForTimeout(1000).catch(() => {});
  }
  return null;
}

// Closes the promo banner on the start page (the big "Introducing ..." card has an X in its corner). Never throws.
async function closeBanner(page, h) {
  try {
    const t = await page.evaluate(() => {
      const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
      const label = (e) => ((e.getAttribute("aria-label") || "") + " " + (e.textContent || "")).replace(/\s+/g, " ").trim();
      const cands = [...document.querySelectorAll('button,[role="button"]')].filter((e) => vis(e) && /^(close|dismiss)?\s*(close|x)?$/i.test(label(e)) && /close|dismiss/i.test(label(e)) && e.getBoundingClientRect().top < 400);
      const e = cands[0];
      if (!e) return null;
      const r = e.getBoundingClientRect();
      return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
    });
    if (t) {
      await h.moveTo(page, t.x, t.y);
      await page.mouse.click(t.x, t.y);
      console.log("Project rotation: closed the start-page banner");
      await page.waitForTimeout(1500).catch(() => {});
    }
  } catch (e) {}
}

// Extra ways to press "New project" when the human-like click did nothing: Playwright element click, then a DOM click.
async function otherClicks(page, oldId) {
  try {
    console.log("Project rotation: no project after the mouse click - trying Playwright's element click");
    const loc = page.getByRole("button", { name: /new project/i }).locator("visible=true").first();
    if (await loc.count().catch(() => 0)) {
      await loc.scrollIntoViewIfNeeded({ timeout: 4000 }).catch(() => {});
      await loc.click({ timeout: 6000, force: true }).catch(() => {});
      const id = await waitForProjectId(page, oldId, 12);
      if (id) return id;
    }
  } catch (e) {}
  try {
    console.log("Project rotation: still no project - trying a DOM click");
    await page.evaluate(() => {
      const RE = /new project|create (a )?(new )?project/i;
      for (const el of document.querySelectorAll('button,[role="button"],a,[tabindex]')) {
        const t = ((el.getAttribute("aria-label") || "") + " " + (el.textContent || "")).replace(/\s+/g, " ").trim();
        if (t.length <= 80 && RE.test(t)) { el.click(); return true; }
      }
      return false;
    });
    const id = await waitForProjectId(page, oldId, 12);
    if (id) return id;
  } catch (e) {}
  return null;
}

// Last resort: open a project that already exists on the start page (a link to /project/<id>, or the first project card).
async function openExistingProject(page, h, oldId) {
  try {
    console.log("Project rotation: opening an existing project from the start page instead");
    const href = await page.evaluate(() => {
      const a = [...document.querySelectorAll('a[href*="/project/"]')].find((e) => e.getBoundingClientRect().width > 0);
      return a ? a.href : null;
    });
    if (href) {
      await safeGoto(page, [href], h, 2);
      const id = await waitForProjectId(page, null, 10);
      if (id) return id;
    }
    // no link: click the first project card under the "New project" button
    const card = await page.evaluate(() => {
      const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 150 && r.height > 80; };
      const btn = [...document.querySelectorAll('button,[role="button"],a,[tabindex]')].find((e) => /new project/i.test(e.textContent || ""));
      const minY = btn ? btn.getBoundingClientRect().bottom : 0;
      const els = [...document.querySelectorAll('[role="link"],[role="button"],a,[tabindex],mat-card,[class*="card"],[class*="project"]')]
        .filter((e) => vis(e) && e.getBoundingClientRect().top >= minY - 5 && !/new project/i.test(e.textContent || "") && !/introducing|try it now/i.test(e.textContent || ""));
      els.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top || a.getBoundingClientRect().left - b.getBoundingClientRect().left);
      let e = els[0];
      if (!e) {
        // cards without link / card markup: find the date written on a card ("Dec 20 - 13:27") and take the box around it
        const date = [...document.querySelectorAll("*")].find((x) => !x.children.length && /^[A-Z][a-z]{2} \d{1,2}\b.*\d{1,2}:\d{2}/.test((x.textContent || "").trim()));
        for (let n = date; n && !e; n = n.parentElement) if (vis(n)) e = n;
      }
      if (!e) return null;
      e.scrollIntoView({ block: "center" });
      const r = e.getBoundingClientRect();
      return { x: r.x + r.width / 2, y: r.y + r.height * 0.35 }; // upper part: edit / delete icons sit at the bottom
    });
    if (card) {
      await h.moveTo(page, card.x, card.y);
      await page.mouse.click(card.x, card.y);
      const id = await waitForProjectId(page, oldId, 15);
      if (id) return id;
    }
  } catch (e) {}
  return null;
}

// Last way on the redesigned start page, which has no "New project" button: its own prompt box ("Create an ad, short film, moodboard").
// One short, harmless prompt is typed (human typing) and sent; Flow opens a NEW project for it (and makes one extra image in it).
// FLOW_PROJECT_VIA_PROMPT=off switches this off. Returns the new project id or null.
async function createViaPrompt(page, h, oldId) {
  if ((process.env.FLOW_PROJECT_VIA_PROMPT || "").toLowerCase() === "off") return null;
  try {
    const makers = [
      () => page.getByPlaceholder(/create an ad|what should we create|what do you want to create/i),
      () => page.getByRole("textbox"),
      () => page.locator('[contenteditable="true"]'),
      () => page.locator("textarea")
    ];
    let box = null;
    for (const mk of makers) {
      try { const l = mk().locator("visible=true").first(); await l.waitFor({ state: "visible", timeout: 2500 }); box = l; break; } catch (e) {}
    }
    if (!box) { console.log("Project rotation: the start page has no prompt box to open a project with"); return null; }
    console.log("::warning::Project rotation: no 'New project' button and no existing project - opening a new project by sending one short prompt from the start page (FLOW_PROJECT_VIA_PROMPT=off to switch off)");
    const b = await box.boundingBox().catch(() => null);
    if (b) { await h.moveTo(page, b.x + b.width * 0.3 + h.rand(-6, 6), b.y + b.height / 2 + h.rand(-3, 3)); await h.pause(120, 400); }
    try {
      await box.click({ timeout: 8000 });
    } catch (e) {
      // Playwright's click timed out (something covers the box or it is not "stable"): a plain mouse click on the box instead
      console.log("Project rotation: the prompt box click timed out - clicking it with the mouse");
      if (!b) throw e;
      await page.mouse.click(b.x + b.width * 0.3, b.y + b.height / 2);
    }
    await h.pause(400, 1100);
    const words = ["a simple pencil sketch of a tree", "a quiet village street in watercolor", "a small boat on a calm lake, storybook style"];
    await h.type(page, words[Math.floor(Math.random() * words.length)]);
    await h.pause(700, 1600);
    const send = page.locator('button:has-text("arrow_forward")').locator("visible=true").last();
    let clicked = false;
    try { if (await send.count() && await send.isEnabled()) { await send.click({ timeout: 5000 }); clicked = true; } } catch (e) {}
    if (!clicked) await page.keyboard.press("Enter");
    return await waitForProjectId(page, oldId, 45);
  } catch (e) {
    console.log("::warning::Project rotation: opening a project from the start page prompt failed: " + String(e && e.message).slice(0, 120));
    return null;
  }
}

// Creates a NEW project (never takes an existing one). Returns { ok, url }. On failure the browser goes back to backUrl (when given).
// viaPrompt = false: the start page prompt box is not used.
async function createProject(page, h, backUrl, viaPrompt) {
  const oldId = pid(page.url()) || pid((readState() || {}).url);
  try {
    fs.mkdirSync(DEBUG_DIR, { recursive: true });
    await h.pause(2500, 6000);
    // pop-ups (first visit or any other) cover the whole start page and swallow the click: openStartPage clears them
    if (!(await openStartPage(page, h))) throw new Error("the Flow start page did not load");
    await h.wander(page);
    let btn = null;
    let tabTries = 0;
    for (let i = 0; i < 12 && !btn; i++) {
      btn = await findNewProject(page).catch(() => null);
      if (!btn) {
        if (i === 4 || i === 8) await dismissWelcome(page, h); // a pop-up that appeared late
        if ((i >= 2 && tabTries === 0) || (i >= 6 && tabTries === 1)) {
          // redesigned start page: "New project" is not on it, it is behind the "Projects" tab (Quick flows / Projects / Academy)
          tabTries++;
          if (tabTries === 1) await page.screenshot({ path: path.join(DEBUG_DIR, "new-project-home.png") }).catch(() => {});
          const tab = await findProjectsTab(page).catch(() => null);
          if (tab) {
            console.log("Project rotation: no 'New project' on the start page - opening the '" + tab.text + "' tab" + (tabTries > 1 ? " (second try)" : ""));
            await h.moveTo(page, tab.x + h.rand(-3, 3), tab.y + h.rand(-2, 2), { size: Math.min(tab.w, tab.h) });
            await h.pause(80, 250);
            await page.mouse.down();
            await h.pause(40, 110);
            await page.mouse.up();
            await h.pause(1800, 3200);
            await page.screenshot({ path: path.join(DEBUG_DIR, "new-project-projects.png") }).catch(() => {});
          } else {
            console.log("Project rotation: no 'Projects' tab found on the start page");
          }
        }
        await h.pause(900, 1500);
      }
    }
    if (!btn) await page.screenshot({ path: path.join(DEBUG_DIR, "new-project-projects.png") }).catch(() => {});
    else await page.screenshot({ path: path.join(DEBUG_DIR, "new-project-home.png") }).catch(() => {});
    let id = null;
    if (!btn) {
      await dumpLabels(page);
      console.log("::warning::Project rotation: no 'New project' button on the start page or the Projects tab (see debug/new-project-labels.txt) - trying the other ways");
      if (viaPrompt !== false) id = await createViaPrompt(page, h, oldId); // a new project from the start page's own prompt box
      if (!id) throw new Error("no 'New project' button found on " + String(page.url()).slice(0, 80) + " and no other way opened a project");
    } else {
      console.log("Project rotation: clicking '" + btn.text + "' at " + Math.round(btn.x) + "," + Math.round(btn.y) + " (button " + Math.round(btn.w) + "x" + Math.round(btn.h) + ")");
      await h.pause(500, 1400);
      await h.moveTo(page, btn.x + h.rand(-3, 3), btn.y + h.rand(-2, 2), { size: Math.min(btn.w, btn.h) });
      await h.pause(80, 250);
      await page.mouse.down();
      await h.pause(40, 110);
      await page.mouse.up();
      for (let i = 0; i < 14 && !id; i++) {
        await h.pause(800, 1200);
        const cur = pid(page.url());
        if (cur && cur !== oldId) { id = cur; break; }
        if (i === 3) await dismissWelcome(page, h); // a pop-up that appeared only after the click
        if (i === 6) {
          // some versions ask for a confirmation first
          const ok = page.locator('[role="dialog"]').locator("visible=true").getByRole("button", { name: /create|continue|start|confirm|done|ok/i }).first();
          if (await ok.count().catch(() => 0)) await ok.click().catch(() => {});
        }
      }
      await page.screenshot({ path: path.join(DEBUG_DIR, "new-project-after-click.png") }).catch(() => {});
      if (!id) id = await otherClicks(page, oldId);
      if (!id && viaPrompt !== false) id = await createViaPrompt(page, h, oldId);
      if (!id) throw new Error("the new project address did not appear after the click");
    }
    await h.pause(5000, 8000);
    await page.screenshot({ path: path.join(DEBUG_DIR, "new-project-created.png") }).catch(() => {});
    return { ok: true, url: projectUrl(page.url()) };
  } catch (e) {
    console.log("::warning::Project rotation: new project not created (" + short(e) + ") - using an existing project, a new one is tried again next run");
    if (backUrl && await safeGoto(page, [backUrl], h, 2)) await h.pause(7000, 11000);
    return { ok: false };
  }
}

// Is a working Flow project open? The sidebar word "Library" (or "All media"), or - on a /project/ address - the project's prompt box
// ("What do you want to create?"). Waits up to ms.
async function sidebarVisible(page, ms) {
  const end = Date.now() + ms;
  for (;;) {
    try {
      const ok = await page.evaluate(() => {
        const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
        for (const e of document.querySelectorAll("*")) {
          if (e.children.length) continue;
          const t = (e.textContent || "").trim();
          if ((t === "Library" || t === "All media") && vis(e)) return true;
        }
        if (/\/project\//.test(location.pathname)) {
          for (const e of document.querySelectorAll('[role="textbox"],textarea,[contenteditable="true"]')) {
            const s = (e.getAttribute("aria-label") || "") + " " + (e.getAttribute("placeholder") || "") + " " + (e.getAttribute("data-placeholder") || "");
            if (/what do you want to create/i.test(s) && vis(e)) return true;
          }
        }
        return false;
      });
      if (ok) return true;
    } catch (e) {}
    if (Date.now() >= end) return false;
    await page.waitForTimeout(700).catch(() => {});
  }
}

// After a failed attempt: tell clearly when the login is fine but no project could be opened or created (so it is not read as a login problem).
async function explainNoProject(page) {
  try {
    const t = await page.locator("body").innerText({ timeout: 4000 }).catch(() => "");
    if (/what should we create|quick flows|projects/i.test(t) && !/sign in/i.test(t.slice(0, 200))) {
      console.log("::error::Flow shows the signed-in start page, so the LOGIN IS FINE - but no project could be opened or created on it (see debug/new-project-home.png, new-project-projects.png, new-project-labels.txt)");
    }
  } catch (e) {}
}

// Loads a project address and says whether a working project is open there. Never throws.
async function tryOpen(page, h, url, label) {
  if (!pid(url)) return false;
  try {
    if (!(await safeGoto(page, [url], h, 2))) return false;
    await h.pause(5000, 8000);
    await dismissWelcome(page, h);
    if (await sidebarVisible(page, 20000)) {
      console.log("Project rotation: using the " + label + " " + String(pid(url)).slice(0, 8));
      return true;
    }
    console.log("::warning::Project rotation: the " + label + " did not open (deleted, or it belongs to another Google account)");
    fs.mkdirSync(DEBUG_DIR, { recursive: true });
    await page.screenshot({ path: path.join(DEBUG_DIR, "saved-project-failed.png") }).catch(() => {});
  } catch (e) { console.log("::warning::Project rotation: the " + label + " failed: " + short(e)); }
  return false;
}

// Remembers the project now open. A new one starts its own count; an existing one keeps the count, so a due rotation is still tried.
function remember(url, isNew) {
  const st = readState() || {};
  const next = Object.assign({ base: homeUrl(), runs: 1, limit: pickLimit() }, st, { url });
  if (st.url && pid(st.url) !== pid(url)) next.previous = st.url;
  if (isNew) Object.assign(next, { runs: 1, limit: pickLimit(), lastRun: String(process.env.GITHUB_RUN_ID || "local") });
  writeState(next);
  if (active.url) active.url = url;
}

// Gets the page into SOME working project, whatever went wrong before. Returns true / false. Never throws.
async function ensureAnyProject(page, h) {
  try {
    if (/accounts\.google\.com/.test(page.url())) {
      console.log("::error::The saved Flow login session is signed out - run the 'Flow Login Refresh' workflow, then run this again");
      return false;
    }
    if (pid(page.url()) && await sidebarVisible(page, 5000)) return true;
    const st = readState() || {};
    const opened = async (isNew) => { remember(projectUrl(page.url()), isNew); return true; };
    const failed = new Set();
    const attempt = async (url, label) => {
      if (!pid(url) || failed.has(pid(url))) return false;
      if (await tryOpen(page, h, url, label)) return true;
      failed.add(pid(url));
      return false;
    };
    if (await attempt(st.url, "saved project")) return opened(false);
    console.log("Project rotation: no working project - creating a new one");
    if ((await createProject(page, h, null, false)).ok) return opened(true);
    if (await attempt(st.previous, "previous project")) return opened(false);
    if (await attempt(configProjectUrl(), "project of config.json")) return opened(false);
    for (const last of [(p) => openExistingProject(page, p, null), (p) => createViaPrompt(page, p, null)]) {
      if (!(await openStartPage(page, h))) break;
      const tab = await findProjectsTab(page).catch(() => null);
      if (tab) { await h.moveTo(page, tab.x, tab.y); await page.mouse.click(tab.x, tab.y); await h.pause(1800, 3000); }
      const before = pid(page.url());
      const id = await last(h);
      if (id && id !== before && await sidebarVisible(page, 20000)) return opened(false);
    }
    await explainNoProject(page);
  } catch (e) { console.log("::warning::Project rotation: opening a project failed: " + short(e)); }
  return false;
}

// Returns false when the Flow sidebar is not there yet (not logged in): the caller tries again after the next page load.
// Returns true once the step is handled (also when nothing had to be done or when it failed).
async function maybeRotate(page, h) {
  if (process.env.FLOW_PROJECT_ROTATION === "off") return true;
  // already handled in this process, but Flow is on its start page again (the tab keeper asks a second time): open a project
  if (handled) { if (!pid(page.url())) await ensureAnyProject(page, h); return true; }
  await dismissWelcome(page, h).catch(() => 0); // first-visit pop-ups (and any other pop-up), if Flow shows them on this page
  if (!(await sidebarVisible(page, 25000))) {
    console.log("Project rotation: sidebar not visible - looking for a working project");
    let ok = false;
    ok = await ensureAnyProject(page, h);
    if (!ok) { console.log("Project rotation: no project ready yet, skipped for now"); return false; }
  }
  handled = true;
  try { await dismissDialogs(page, h); } catch (e) {}

  const base = homeUrl();
  const runId = String(process.env.GITHUB_RUN_ID || "local");
  let st = readState();
  let due = false;
  if (!st) {
    st = { base, url: null, runs: 1, limit: pickLimit(), lastRun: runId };
    console.log("Project rotation: no saved counter, starting at run 1 of " + st.limit);
  } else if (st.lastRun !== runId) {
    st.lastRun = runId;
    if (st.runs >= st.limit) due = true; else st.runs += 1;
  }

  if (due) {
    console.log("Project rotation: " + st.runs + " runs done in this project (limit " + st.limit + ") - creating a new project");
    const inUse = pid(page.url()) ? projectUrl(page.url()) : st.url;
    writeState(st);
    const res = await createProject(page, h, inUse, true);
    if (res.ok) {
      st.previous = st.url || inUse;
      st.url = res.url;
      st.runs = 1;
      st.limit = pickLimit();
      console.log("Project rotation: new project " + String(pid(st.url)).slice(0, 8) + " is in use, the next one after " + st.limit + " runs");
    } else {
      if (!pid(page.url()) || !(await sidebarVisible(page, 20000))) { await ensureAnyProject(page, h); st = readState() || st; }
    }
    try { await dismissDialogs(page, h); } catch (e) {}
  } else {
    const want = st.url;
    if (pid(want) && pid(page.url()) !== pid(want)) {
      console.log("Project rotation: opening the project in use (" + String(pid(want)).slice(0, 8) + ")");
      writeState(st);
      if (!(await tryOpen(page, h, want, "project in use"))) { await ensureAnyProject(page, h); st = readState() || st; }
      try { await dismissDialogs(page, h); } catch (e) {}
    }
    console.log("Project rotation: run " + st.runs + " of " + st.limit + " in project " + String(pid(st.url || page.url())).slice(0, 8));
  }

  st.base = base;
  writeState(st);
  active.base = base;
  active.url = st.url || null;
  installRedirect(page);
  return true;
}

module.exports = { maybeRotate, dismissDialogs, dismissWelcome };
module.exports.ensureAnyProject = ensureAnyProject; // separate line: camoufox_host.js patches the line above by its exact text
