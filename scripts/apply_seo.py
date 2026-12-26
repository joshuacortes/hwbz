#!/usr/bin/env python3
"""Apply SEO head tags to every HWBZ page. Idempotent: rerunning replaces
the block between <!-- SEO:START --> and <!-- SEO:END --> and refreshes
title/meta description. Also regenerates sitemap.xml and robots.txt."""
import html
import json
import os
import re
from datetime import date

ROOT = os.path.join(os.path.dirname(__file__), "..")
BASE = "https://hwbzstaffing.com"
TODAY = date.today().isoformat()

# path -> (title, description, indexable)
MAIN = {
    "index.html": (
        "Healthcare Jobs in Southern California | HWBZ Staffing",
        "Find Caregiver, CNA, LVN and healthcare support jobs across Southern "
        "California. New employer listings added every other day — apply directly.",
        True,
    ),
    "jobs.html": (
        "Caregiver, CNA & LVN Jobs in Southern California | HWBZ Staffing",
        "Browse live Caregiver, CNA, LVN, Resident Assistant, Patient Transporter "
        "and Medical Receptionist openings across six Southern California counties.",
        True,
    ),
    "career-salaries.html": (
        "Healthcare Salaries in California – CNA, LVN & Caregiver Pay | HWBZ Staffing",
        "See what CNAs, LVNs, caregivers and other healthcare roles earn in "
        "California, with salary ranges by role to help you plan your next move.",
        True,
    ),
    "candidates.html": (
        "For Job Seekers – Healthcare Careers in Southern California | HWBZ Staffing",
        "Looking for healthcare work in Southern California? HWBZ Staffing connects "
        "caregivers, CNAs, LVNs and support staff with employers who are hiring now.",
        True,
    ),
    "hire.html": (
        "Hire Healthcare Staff in Southern California | HWBZ Staffing",
        "Post a job and hire caregivers, CNAs, LVNs and healthcare support staff "
        "across Los Angeles, Orange, Riverside, San Bernardino, Kern and Ventura counties.",
        True,
    ),
    "contact.html": (
        "Contact HWBZ Staffing | Healthcare Staffing in Southern California",
        "Get in touch with HWBZ Staffing about healthcare jobs or hiring in "
        "Southern California. Questions about a listing? Reach out and we'll help.",
        True,
    ),
    "apply.html": (
        "Post Your Resume – Healthcare Jobs | HWBZ Staffing",
        "Post your resume with HWBZ Staffing and get matched with Caregiver, CNA, "
        "LVN and healthcare support openings across Southern California.",
        True,
    ),
    "register.html": (
        "Candidate Sign In | HWBZ Staffing",
        "Sign in to HWBZ Staffing to browse job listings, save jobs, and manage "
        "your applications.",
        False,
    ),
    "login.html": (
        "Employer Sign In | HWBZ Staffing",
        "Employer sign in for HWBZ Staffing. Manage your job postings and review "
        "applicants for healthcare roles across Southern California.",
        False,
    ),
    "privacy.html": (
        "Privacy Policy | HWBZ Staffing",
        "Read HWBZ Staffing's Privacy Policy to learn how we collect, use, and "
        "protect your personal information.",
        True,
    ),
    "terms.html": (
        "Terms and Conditions | HWBZ Staffing",
        "Read the terms and conditions for using HWBZ Staffing's job search and "
        "recruitment services.",
        True,
    ),
    "upload-resume.html": (
        "Upload Your Resume | HWBZ Staffing",
        "Upload your resume to HWBZ Staffing and apply faster to Caregiver, CNA, "
        "LVN and healthcare support jobs across Southern California.",
        True,
    ),
    "add-job.html": (
        "Post a Job | HWBZ Staffing",
        "Add your healthcare job listing to HWBZ Staffing and reach caregivers, "
        "CNAs, LVNs and support staff across Southern California.",
        True,
    ),
    "career/browse-jobs-in-california.html": (
        "Browse Healthcare Jobs in California by City | HWBZ Staffing",
        "Browse Caregiver, CNA and LVN jobs by city across California. Find "
        "healthcare openings near you and apply today through HWBZ Staffing.",
        True,
    ),
    "career/cna-salary-california.html": (
        "CNA Salary in California – How Much Do CNAs Make? | HWBZ Staffing",
        "How much do CNAs make in California? See CNA salary ranges, hourly pay "
        "and what affects earnings, plus current CNA openings near you.",
        True,
    ),
}

HEALTHCARE_ROLES = {"Caregiver", "CNA", "LVN"}


def canonical_for(path):
    if path == "index.html":
        return BASE + "/"
    if path.startswith("career/"):
        return f"{BASE}/{path}"
    return f"{BASE}/{path[:-5]}"  # extensionless, matches nav/sitemap


def breadcrumb(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    }


def seo_block(path, title, desc, indexable, crumbs):
    url = canonical_for(path)
    t, d = html.escape(title, quote=True), html.escape(desc, quote=True)
    robots = "index, follow" if indexable else "noindex, follow"
    if path == "index.html":
        ld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Organization",
                    "name": "HWBZ Staffing",
                    "url": BASE + "/",
                    "description": "Healthcare staffing connecting job seekers with "
                    "Caregiver, CNA, LVN and healthcare support roles across "
                    "Southern California.",
                    "areaServed": "Southern California",
                },
                {
                    "@type": "WebSite",
                    "name": "HWBZ Staffing",
                    "url": BASE + "/",
                    "potentialAction": {
                        "@type": "SearchAction",
                        "target": BASE + "/jobs?q={search_term_string}",
                        "query-input": "required name=search_term_string",
                    },
                },
            ],
        }
    else:
        ld = {"@context": "https://schema.org", **breadcrumb(crumbs)}
    lines = [
        "<!-- SEO:START -->",
        f"<title>{t}</title>",
        f'<meta name="description" content="{d}">',
        f'<meta name="robots" content="{robots}">',
        f'<link rel="canonical" href="{url}">',
        '<meta name="theme-color" content="#0a5d8f">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="HWBZ Staffing">',
        f'<meta property="og:title" content="{t}">',
        f'<meta property="og:description" content="{d}">',
        f'<meta property="og:url" content="{url}">',
        '<meta name="twitter:card" content="summary">',
        f'<meta name="twitter:title" content="{t}">',
        f'<meta name="twitter:description" content="{d}">',
        '<script type="application/ld+json">'
        + json.dumps(ld, ensure_ascii=False)
        + "</script>",
        "<!-- SEO:END -->",
    ]
    return "\n".join(lines)


def apply(path, title, desc, indexable, crumbs):
    full = os.path.join(ROOT, path)
    s = open(full, encoding="utf-8").read()
    s = re.sub(r"<!-- SEO:START -->.*?<!-- SEO:END -->\n?", "", s, flags=re.S)
    s = re.sub(r"<title>[^<]*</title>\s*", "", s, count=1)
    s = re.sub(r'<meta name="description"[^>]*>\s*', "", s, count=1)
    block = seo_block(path, title, desc, indexable, crumbs)
    if "</head>" in s:
        s = s.replace("</head>", block + "\n</head>", 1)
    else:
        s = s.replace("<head>", "<head>\n" + block, 1)
    open(full, "w", encoding="utf-8").write(s)


def main():
    changed = []
    sitemap = []  # (url, priority)

    for path, (title, desc, indexable) in MAIN.items():
        label = title.split(" | ")[0].split(" – ")[0]
        crumbs = [("Home", BASE + "/")]
        if path.startswith("career/"):
            crumbs.append(("Browse Jobs in California",
                           BASE + "/career/browse-jobs-in-california.html"))
        if path != "index.html":
            crumbs.append((label, canonical_for(path)))
        apply(path, title, desc, indexable, crumbs)
        changed.append(path)
        if indexable:
            pri = "1.00" if path == "index.html" else "0.90" if path == "jobs.html" \
                else "0.80" if "browse" in path else "0.70"
            sitemap.append((canonical_for(path), pri))

    career_dir = os.path.join(ROOT, "career")
    for name in sorted(os.listdir(career_dir)):
        path = f"career/{name}"
        if not name.endswith(".html") or name == ".html" or path in MAIN:
            continue
        s = open(os.path.join(ROOT, path), encoding="utf-8").read()
        m = re.search(r"<title>(.+?) Jobs in (.+?) - Hiring Now Apply Today</title>", s)
        if not m:
            # Already processed on a rerun: recover role/city from canonical title
            m = re.search(r"<title>(.+?) Jobs in (.+?), CA", s)
        if not m:
            print("SKIP (unparsed title):", path)
            continue
        role, city = m.group(1).strip(), m.group(2).strip()
        title = f"{role} Jobs in {city}, CA – Hiring Now | HWBZ Staffing"
        if len(title) > 75:
            title = f"{role} Jobs in {city}, CA | HWBZ Staffing"
        if role in HEALTHCARE_ROLES:
            desc = (f"Looking for {role} jobs in {city}, CA? Browse live openings "
                    f"from local healthcare employers and apply today through HWBZ Staffing.")
        else:
            desc = (f"Looking for {role} jobs in {city}, CA? Browse current "
                    f"openings and apply today through HWBZ Staffing.")
        crumbs = [
            ("Home", BASE + "/"),
            ("Browse Jobs in California", BASE + "/career/browse-jobs-in-california.html"),
            (f"{role} Jobs in {city}", canonical_for(path)),
        ]
        apply(path, title, desc, True, crumbs)
        changed.append(path)
        sitemap.append((canonical_for(path), "0.60"))

    urls = "\n".join(
        f"<url>\n  <loc>{u}</loc>\n  <lastmod>{TODAY}</lastmod>\n"
        f"  <priority>{p}</priority>\n</url>"
        for u, p in sitemap
    )
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + "\n</urlset>\n"
    )
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\n\nSitemap: https://hwbzstaffing.com/sitemap.xml\n"
    )
    changed += ["sitemap.xml", "robots.txt", "scripts/apply_seo.py"]
    manifest = os.path.join(
        ROOT, "..", "goals", "hwbz-county-job-listings-monitor",
        "hidden_files", "push-paths-seo.bin")
    with open(manifest, "wb") as f:
        f.write(("\0".join(changed) + "\0").encode())
    print(f"pages updated: {len(changed) - 3}, sitemap urls: {len(sitemap)}")


if __name__ == "__main__":
    main()
