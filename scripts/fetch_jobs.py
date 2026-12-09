#!/usr/bin/env python3
"""
Job import for HWBZ Staffing (hwbzstaffing.com) — every other day.

Fetches fresh listings from the Adzuna API for the seven roles HWBZ
wants to show, across Los Angeles plus the five surrounding counties
(Kern, San Bernardino, Orange, Ventura, Riverside — searched via
their anchor cities below), and writes them into data/jobs.json
(the file jobs.html already loads). Each listing keeps Adzuna's
redirect_url as its Apply Now link, so Apply opens the live
listing on the employer's / job-board site in a new tab.

Run by .github/workflows/daily-jobs.yml every other day.
Use --replace on the first run to clear the old board first:
the 9 listings in jobs.json as of 2026-12-08 are all dated
2025-12-09/10 (5 CNA, 2 Caregiver, 2 car detailing) and have
no live apply link (all point to /apply). Without --replace,
hand-posted jobs are kept and recent Adzuna jobs are kept.

It needs two GitHub Secrets on the repo:
  ADZUNA_APP_ID
  ADZUNA_APP_KEY
Get them free at https://developer.adzuna.com/signup

IMPORTANT — Adzuna terms: publishing Adzuna ad listings is a
permitted use, with "Adzuna" attribution on each advert. But any
use by a commercial organisation is only a 14-day trial unless
Adzuna agrees a licence in writing. HWBZ is a commercial staffing
site, so treat the free key as a trial and contact Adzuna for a
licence before relying on this feed long-term:
https://developer.adzuna.com/docs/terms_of_service

Usage:
  ADZUNA_APP_ID=... ADZUNA_APP_KEY=... python3 scripts/fetch_jobs.py
  ADZUNA_APP_ID=... ADZUNA_APP_KEY=... python3 scripts/fetch_jobs.py --replace

Why not scrape Indeed / employer careers pages directly: Indeed's
terms forbid bot/data-mining access without written permission and
it blocks automation with Cloudflare/CAPTCHAs; employer careers
pages each need a different scraper and go stale with no close
signal. Adzuna aggregates those same employers' live listings
(Indeed, LinkedIn, ZipRecruiter, direct employer sites) with a
redirect_url per job, which is the stable way to do this at scale.
"""

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS_PATH = os.path.join(ROOT, "data", "jobs.json")

API_BASE = "https://api.adzuna.com/v1/api/jobs/us/search"
# Anchor city per county — Adzuna's `where` is fuzzy city/region
# text, so a county seat is the reliable query for each county.
# (county name, anchor city)
LOCATIONS = [
    ("Los Angeles County", "Los Angeles"),
    ("Kern County", "Bakersfield"),
    ("San Bernardino County", "San Bernardino"),
    ("Orange County", "Santa Ana"),
    ("Ventura County", "Ventura"),
    ("Riverside County", "Riverside"),
]
WHERE = "Los Angeles"  # fallback display location if a result has none
MAX_DAYS_OLD = 7          # only fetch jobs posted in the last 7 days
RESULTS_PER_PAGE = 50
PAGES_PER_QUERY = 1       # 1 page x 7 roles x 6 locations = 42 API calls/run
KEEP_DAYS = 14            # drop Adzuna jobs older than this from jobs.json
MAX_JOBS = 400            # cap on total listings kept in jobs.json

# (Adzuna search term, display title used on the site)
QUERIES = [
    ("Caregiver", "Caregiver"),
    ("healthcare support entry level", "Healthcare Support"),
    ("resident assistant", "Resident Assistant"),
    ("Patient Transporter", "Patient Transporter"),
    ("Medical receptionist", "Medical Receptionist"),
    ("CNA", "CNA"),
    ("LVN", "LVN"),
]


def fetch_page(app_id, app_key, what, where, page):
    params = {
        "app_id": app_id,
        "app_key": app_key,
        "results_per_page": RESULTS_PER_PAGE,
        "what": what,
        "where": where,
        "max_days_old": MAX_DAYS_OLD,
        "sort_by": "date",
        "content-type": "application/json",
    }
    url = f"{API_BASE}/{page}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def normalise(result, display_title):
    company = (result.get("company") or {}).get("display_name") or "HWBZ Staffing"
    location = (result.get("location") or {}).get("display_name") or WHERE
    contract = (result.get("contract_time") or "").lower()
    job_type = "Part-Time" if contract == "part_time" else "Full-Time"

    description = (result.get("description") or "").strip()
    salary_min = result.get("salary_min")
    salary_max = result.get("salary_max")
    if salary_min or salary_max:
        if salary_min and salary_max:
            salary = f"Salary: ${salary_min:,.0f} - ${salary_max:,.0f}"
        elif salary_min:
            salary = f"Salary: from ${salary_min:,.0f}"
        else:
            salary = f"Salary: up to ${salary_max:,.0f}"
        if result.get("salary_is_predicted"):
            salary += " (Adzuna estimate)"
        description = f"{salary}\n\n{description}" if description else salary

    created = (result.get("created") or "")[:10] or date.today().isoformat()
    return {
        "title": display_title,
        "company": company,
        "location": location,
        "type": job_type,
        "description": description[:4000],
        "posted": created,
        "apply_url": result.get("redirect_url") or "/apply",
        "view_all_url": "/jobs",
        "source": "Adzuna",
        "adzuna_id": str(result.get("id")),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replace", action="store_true",
                        help="Clear all existing jobs.json listings first, "
                             "then fill the board only with this run's jobs.")
    args = parser.parse_args()

    app_id = os.environ.get("ADZUNA_APP_ID")
    app_key = os.environ.get("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        print("ERROR: ADZUNA_APP_ID and ADZUNA_APP_KEY are not set.", file=sys.stderr)
        print("Add them as GitHub Secrets on joshuacortes/hwbz "
              "(Settings > Secrets and variables > Actions).", file=sys.stderr)
        return 2

    with open(JOBS_PATH, encoding="utf-8") as f:
        existing = json.load(f)

    if args.replace:
        print(f"--replace: clearing {len(existing)} existing listings first.")
        manual, kept = [], []
    else:
        # Keep hand-posted jobs (no adzuna_id) exactly as they are.
        manual = [j for j in existing if not j.get("adzuna_id")]
        # Keep recent Adzuna jobs so a quiet day doesn't wipe the board.
        cutoff = (date.today() - timedelta(days=KEEP_DAYS)).isoformat()
        kept = [j for j in existing
                if j.get("adzuna_id") and (j.get("posted") or "") >= cutoff]

    seen = {j.get("adzuna_id") for j in kept}
    seen_urls = {j.get("apply_url") for j in kept}
    new_jobs = []

    for county, where in LOCATIONS:
        for what, display_title in QUERIES:
            fetched = 0
            for page in range(1, PAGES_PER_QUERY + 1):
                try:
                    data = fetch_page(app_id, app_key, what, where, page)
                except Exception as exc:  # noqa: BLE001 - log and move on
                    print(f"  {county} / {what} page {page}: FAILED ({exc})")
                    break
                results = data.get("results") or []
                fetched += len(results)
                for result in results:
                    adzuna_id = str(result.get("id"))
                    url = result.get("redirect_url")
                    if adzuna_id in seen or url in seen_urls:
                        continue
                    seen.add(adzuna_id)
                    seen_urls.add(url)
                    new_jobs.append(normalise(result, display_title))
                if len(results) < RESULTS_PER_PAGE:
                    break
                time.sleep(1)  # stay well under Adzuna's 25/min limit
            print(f"  {county} / {what}: {fetched} fetched, "
                  f"{len(new_jobs)} new so far")

    merged = manual + kept + new_jobs
    # Newest first, manual jobs stay at the top in their original order.
    merged = manual + sorted(kept + new_jobs,
                             key=lambda j: j.get("posted") or "", reverse=True)
    merged = merged[:MAX_JOBS]

    with open(JOBS_PATH, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"Done: {len(new_jobs)} new, {len(kept)} recent kept, "
          f"{len(manual)} manual kept, {len(merged)} total in jobs.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
