#!/usr/bin/env python3
"""Reel intake, entry point.

Runs fetch_transcripts.main() but replaces the "read one transcript" step with a page reader that works like a person
on the FREE SpeakApp plan: it gets past the "Get SpeakApp Pro" pop-up (Log out -> "No thanks" -> home page), opens the
transcript from the home list, scrolls to the end, and takes the text with the page's Copy button (falls back to the
text on the page). A page that still shows the transcript LIST is never accepted as a transcript.
No paid API is used: everything here is what the normal web page shows a free account.
"""
import json
import re
import sys

import fetch_transcripts as ft

# small close/skip buttons on the offers
SKIP_BUTTONS = re.compile(r"^\s*(no,?\s*thanks?|no thank you|maybe later|not now|skip|dismiss|close|got it|"
                          r"continue with free|continue for free|stay on free|i'?ll pass)\W*$", re.I)
PRO_MODAL = re.compile(r"Get SpeakApp Pro", re.I)
LIST_MARK = "Add to folder"  # shows once per recording on the home list, never on a single transcript page

SCROLL_JS = """() => {
  for (const el of document.querySelectorAll('*')) {
    const s = getComputedStyle(el);
    if ((s.overflowY === 'auto' || s.overflowY === 'scroll') && el.scrollHeight > el.clientHeight) {
      el.scrollTop = el.scrollHeight;
    }
  }
  window.scrollTo(0, document.body.scrollHeight);
}"""


def load_seen():
    """None only on a real first run. A damaged _seen.json stops the run instead of starting over, because a
    fresh start would save the newest recordings again as "pending", over files already marked "made"."""
    if not ft.SEEN.exists():
        return None
    return json.loads(ft.SEEN.read_text(encoding="utf-8"))


def _vis(loc):
    try:
        return loc.is_visible()
    except Exception:
        return False


def looks_like_list(text):
    return text.count(LIST_MARK) >= 2


def dismiss_popups(page):
    """Get past the subscribe / discount offers. Free plan: the big "Get SpeakApp Pro" box has a small "Log out"
    link, which leads to a discount offer, and "No thanks" there goes back to the home page. Safe when there is none."""
    steps = 0
    for _ in range(5):
        hit = False
        if _vis(page.get_by_text(PRO_MODAL).first):
            try:
                page.get_by_text("Log out", exact=True).first.click(timeout=3000)
                ft.probe_log("  pop-up: Pro box -> clicked Log out")
                hit = True
            except Exception as e:
                ft.probe_log("  pop-up: Pro box but Log out click failed: %s" % type(e).__name__)
        if not hit:
            for finder in (lambda: page.get_by_role("button", name=SKIP_BUTTONS).first,
                           lambda: page.get_by_text(SKIP_BUTTONS).first,
                           lambda: page.locator('[aria-label="Close" i], button[title="Close" i]').first):
                try:
                    el = finder()
                    if _vis(el):
                        label = (el.inner_text(timeout=1000) or "").strip()[:30]
                        el.click(timeout=3000)
                        ft.probe_log("  pop-up: clicked '%s'" % label)
                        hit = True
                        break
                except Exception:
                    continue
        if not hit:
            break
        steps += 1
        page.wait_for_timeout(1800)
    return steps


def prefix_of(rec):
    p = rec.get("preview")
    if isinstance(p, str):
        return re.sub(r"\s+", " ", p).strip()[:20]
    return ""


def from_start(text, prefix):
    """Cut page noise before the transcript, and say whether the transcript start was found."""
    flat = re.sub(r"[ \t]+", " ", text)
    if prefix:
        i = flat.find(prefix)
        if i >= 0:
            return flat[i:].strip(), True
        return flat.strip(), False
    return flat.strip(), True


def open_transcript(page, title):
    """Click the recording in the home list until its own page is open (no list on the screen)."""
    for attempt in range(3):
        dismiss_popups(page)
        clicked = False
        for label, exact in ((title, True), (title, False), (title[:25], False)):
            if not label or clicked:
                continue
            try:
                loc = page.get_by_text(label, exact=exact).first
                loc.scroll_into_view_if_needed(timeout=5000)
                loc.click(timeout=6000)
                clicked = True
            except Exception as e:
                ft.probe_log("  click attempt %d '%s' failed: %s" % (attempt + 1, label[:20], type(e).__name__))
        if not clicked:
            continue
        for _ in range(8):
            page.wait_for_timeout(1000)
            if dismiss_popups(page):
                break  # an offer appeared after the click: close it and click again
            if not looks_like_list(ft.visible_text(page)):
                return True
        ft.probe_log("  attempt %d: still the list" % (attempt + 1))
    return False


def go_home(page, ws):
    page.goto(ft.APP_URL + ("?ws=%s" % ws if ws else ""), wait_until="domcontentloaded", timeout=30000)
    ft.settle(page, 2500)
    if ft.is_login_page(page):  # the Log out step really ended the session: sign in again
        ft.probe_log("  session ended, signing in again")
        ft.login(page)
        page.goto(ft.APP_URL + ("?ws=%s" % ws if ws else ""), wait_until="domcontentloaded", timeout=30000)
        ft.settle(page, 2500)


def fetch_detail_text(page, ctx, captured, rec):
    rid = ft.rec_id(rec)
    title = str(ft.pick(rec, ft.TITLE_KEYS) or "")
    prefix = prefix_of(rec)
    ws = ft.workspace_id(captured)
    try:
        ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin="https://app.speakapp.com")
    except Exception as e:
        ft.probe_log("clipboard permission not granted: %s" % type(e).__name__)
    try:
        go_home(page, ws)
        start = len(captured)
        opened = open_transcript(page, title)
        for _ in range(3):  # long transcripts need scrolling to be fully on the page
            try:
                page.evaluate(SCROLL_JS)
            except Exception:
                pass
            page.wait_for_timeout(700)
        ft.shot(page, "detail-" + ft.safe_id(rid)[:8])
        ft.probe_log("%s -> %s (transcript page opened: %s)" % (rid, page.url, opened))
        if not opened:
            return "", ""

        t = ft.text_from_captured(captured, rid, start)  # the page's own data call, if it carries the text
        if t and not looks_like_list(t):
            return t, "api"

        # with no preview to check against, a shared title could give another recording's text
        same = [r for r in ft.find_recordings(captured) if str(ft.pick(r, ft.TITLE_KEYS) or "") == title]
        if not prefix and len(same) > 1:
            ft.probe_log("  %d recordings share this title and there is no preview: skipped" % len(same))
            return "", ""

        # the page's Copy button
        try:
            btn = page.get_by_role("button", name=re.compile(r"copy", re.I)).first
            if not _vis(btn):
                btn = page.get_by_text(re.compile(r"^\s*copy( text| transcript)?\s*$", re.I)).first
            btn.click(timeout=5000)
            page.wait_for_timeout(600)
            clip = page.evaluate("navigator.clipboard.readText()") or ""
            text, found = from_start(clip, prefix)
            ft.probe_log("  copy button: %d chars, starts like the transcript: %s" % (len(text), found))
            if found and len(text) >= 40 and not looks_like_list(text):
                return text, "copy-button"
        except Exception as e:
            ft.probe_log("  copy button failed: %s" % type(e).__name__)

        # the text shown on the page
        body = ft.visible_text(page)
        text, found = from_start(body, prefix)
        ft.probe_log("  page text: %d chars, starts like the transcript: %s, list page: %s"
                     % (len(text), found, looks_like_list(text)))
        if found and len(text) >= 40 and not looks_like_list(text):
            return text, "page-text"
    except Exception as e:
        ft.probe_log("page reader failed: %s %s" % (type(e).__name__, e))
    return "", ""


ft.fetch_detail_text = fetch_detail_text
ft.load_seen = load_seen

if __name__ == "__main__":
    sys.exit(ft.main())
