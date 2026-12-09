#!/usr/bin/env python3
"""Inject the shared HWBZ header + footer into every .html page.

Repeatable: running it twice is a no-op for pages already converted
(the new header/footer are recognised and left in place).

What it does per page (root *.html + career/*.html):
  * replaces the existing <header>...</header> block with HEADER_HTML
  * replaces the existing <footer>...</footer> block with FOOTER_HTML
  * removes every old inline `function toggleMenu() {...}` script
    (site.js replaces it; 4 files carry the script twice)
  * adds <link rel="stylesheet" href="/assets/css/site.css"> in <head>
  * adds <script src="/assets/js/site.js" defer></script> before </body>
  * add-job.html has no header/footer: the header is inserted after
    <body> and the footer before </body> instead.

It does NOT touch page content, titles, job listings, Jotform or
app.js scripts, data/jobs.json, sitemap.xml or CNAME.

Usage:
    python3 scripts/apply_nav_footer.py [--check]
    --check only reports what would change, without writing.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

HEADER_HTML = """<header class="site-header">
  <div class="site-header-inner">
    <a class="site-logo" href="/">HWBZ <span>Staffing</span></a>
    <nav class="site-nav" id="site-nav" aria-label="Main navigation">
      <a href="/jobs" data-nav="/jobs">Find Jobs</a>
      <a href="/career-salaries" data-nav="/career-salaries">Salaries</a>
      <a href="/candidates" data-nav="/candidates">Candidates</a>
      <a href="/apply" data-nav="/apply">Post Your Resume</a>
      <a href="/hire" data-nav="/hire">Employers</a>
      <a href="/contact" data-nav="/contact">Contact</a>
      <a href="/login" class="site-nav-action">Sign In</a>
      <a href="/hire" class="site-nav-action site-nav-cta">Post a Job</a>
    </nav>
    <div class="site-header-actions">
      <a class="site-signin" href="/login">Sign In</a>
      <a class="site-cta" href="/hire">Post a Job</a>
    </div>
    <button class="site-menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu"><span></span><span></span><span></span></button>
  </div>
</header>"""

FOOTER_HTML = """<footer class="site-footer">
  <div class="site-footer-inner">
    <div class="site-footer-col site-footer-about">
      <a class="site-footer-logo" href="/">HWBZ <span>Staffing</span></a>
      <p>HWBZ Staffing connects job seekers with healthcare and support roles across Los Angeles and Southern California — and helps employers hire fast.</p>
      <address>
        215 S Vermont Ave.<br>
        Los Angeles, CA 90004<br>
        <a href="tel:+16572396371">(657) 239-6371</a><br>
        <a href="mailto:hwbzstaffing@gmail.com">hwbzstaffing@gmail.com</a><br>
        <a href="https://maps.app.goo.gl/pbJGUQ7FNWwj7v7v6">Directions</a>
      </address>
    </div>
    <div class="site-footer-col">
      <h3>Job Seekers</h3>
      <a href="/jobs">Browse Jobs</a>
      <a href="/apply">Post Your Resume</a>
      <a href="/upload-resume">Upload Resume</a>
      <a href="/career-salaries">Find Salaries</a>
      <a href="/career/browse-jobs-in-california">Jobs in California</a>
    </div>
    <div class="site-footer-col">
      <h3>Employers</h3>
      <a href="/hire">Post a Job</a>
      <a href="/login">Employers Sign In</a>
      <a href="/add-job">Add a Job</a>
    </div>
    <div class="site-footer-col">
      <h3>Popular Roles</h3>
      <a href="/career/caregiver-los-angeles.html">Caregiver Jobs</a>
      <a href="/career/cna-los-angeles.html">CNA Jobs</a>
      <a href="/career/lvn-los-angeles.html">LVN Jobs</a>
      <a href="/jobs">Patient Transporter Jobs</a>
      <a href="/jobs">Medical Receptionist Jobs</a>
      <a href="/jobs">Resident Assistant Jobs</a>
    </div>
  </div>
  <div class="site-footer-bottom">
    <div class="site-footer-bottom-inner">
      <span>&copy; <span data-site-year>2026</span> HWBZ Staffing. All rights reserved.</span>
      <span class="site-footer-legal"><a href="/privacy">Privacy Policy</a><a href="/terms">Terms</a></span>
    </div>
  </div>
</footer>"""

CSS_LINK = '<link rel="stylesheet" href="/assets/css/site.css">'
JS_TAG = '<script src="/assets/js/site.js" defer></script>'

HEADER_RE = re.compile(r"<header\b[^>]*>.*?</header>", re.S)
FOOTER_RE = re.compile(r"<footer\b[^>]*>.*?</footer>", re.S)
# Old inline toggleMenu scripts (two variants in the repo; some files
# carry the block twice). Script bodies contain no '<', so [^<]* is safe.
TOGGLE_RE = re.compile(r"<script>\s*function toggleMenu\(\)[^<]*</script>\s*", re.S)
HEAD_CLOSE_RE = re.compile(r"</head\s*>", re.I)
BODY_OPEN_RE = re.compile(r"<body\b[^>]*>", re.I)
BODY_CLOSE_RE = re.compile(r"</body\s*>", re.I)


def process(path, check=False):
    """Convert one file. Returns (changed: bool, notes: list[str])."""
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="surrogateescape")
    orig = text
    notes = []

    headers = HEADER_RE.findall(text)
    footers = FOOTER_RE.findall(text)
    already_new = 'class="site-header"' in text and 'class="site-footer"' in text

    if already_new:
        notes.append("already converted")
    elif len(headers) == 1 and len(footers) == 1:
        text = HEADER_RE.sub(lambda _: HEADER_HTML, text, count=1)
        text = FOOTER_RE.sub(lambda _: FOOTER_HTML, text, count=1)
        notes.append("header+footer replaced")
    elif len(headers) == 0 and len(footers) == 0:
        # add-job.html: no header/footer at all.
        m = BODY_OPEN_RE.search(text)
        if not m:
            # Not a real page at all (e.g. career/.html, a 1-byte stray
            # file). Leave it alone and report it as skipped.
            return False, ["SKIP: no header/footer and no <body> — not a page"]
        text = text[: m.end()] + "\n" + HEADER_HTML + text[m.end():]
        m2 = BODY_CLOSE_RE.search(text)
        if not m2:
            return False, ["ERROR: no </body> to insert footer before"]
        text = text[: m2.start()] + FOOTER_HTML + "\n" + text[m2.start():]
        notes.append("header+footer inserted (page had none)")
    else:
        return False, [
            f"ERROR: unexpected header count={len(headers)} "
            f"footer count={len(footers)} — skipped"
        ]

    toggles = len(TOGGLE_RE.findall(text))
    if toggles:
        text = TOGGLE_RE.sub("", text)
        notes.append(f"removed {toggles} toggleMenu script(s)")

    if "/assets/css/site.css" not in text:
        if not HEAD_CLOSE_RE.search(text):
            return False, ["ERROR: no </head> for site.css link"]
        text = HEAD_CLOSE_RE.sub(CSS_LINK + "\n</head>", text, count=1)
        notes.append("site.css linked")
    if "/assets/js/site.js" not in text:
        if not BODY_CLOSE_RE.search(text):
            return False, ["ERROR: no </body> for site.js script"]
        text = BODY_CLOSE_RE.sub(JS_TAG + "\n</body>", text, count=1)
        notes.append("site.js linked")

    if "toggleMenu" in text:
        return False, ["ERROR: toggleMenu still present after conversion"]
    # Old header markup uses <div class="nav-container">; the string
    # also appears in old inline <style> blocks (.nav-container { ... })
    # on main pages, which are harmless CSS and are left in place.
    if 'class="nav-container"' in text:
        return False, ["ERROR: old nav-container markup still present"]

    changed = text != orig
    if changed and not check:
        path.write_bytes(text.encode("utf-8", errors="surrogateescape"))
    return changed, notes


def main():
    check = "--check" in sys.argv
    files = sorted(ROOT.glob("*.html")) + sorted((ROOT / "career").glob("*.html"))
    changed = skipped = 0
    problems = []
    for path in files:
        try:
            did_change, notes = process(path, check=check)
        except Exception as exc:  # noqa: BLE001 - report per file, keep going
            problems.append(f"{path.relative_to(ROOT)}: ERROR {exc}")
            skipped += 1
            continue
        if any(n.startswith("ERROR") for n in notes):
            problems.append(f"{path.relative_to(ROOT)}: {'; '.join(notes)}")
            skipped += 1
        elif any(n.startswith("SKIP") for n in notes):
            print(f"  skipped: {path.relative_to(ROOT)}: {'; '.join(notes)}")
            skipped += 1
        elif did_change:
            changed += 1
    print(f"files scanned: {len(files)}")
    print(f"files changed: {changed}")
    print(f"files skipped with problems: {skipped}")
    for problem in problems:
        print("  PROBLEM:", problem)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
