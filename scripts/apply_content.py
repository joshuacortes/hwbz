#!/usr/bin/env python3
"""Add human-tone SEO/AEO body content to HWBZ pages. Idempotent via
<!-- CONTENT:START/END --> markers. Salary page body is fully rewritten.
Pay figures: BLS OEWS May 2025 (California), checked Dec 2026."""
import hashlib
import html
import json
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..")


def pick(seed, options, n=1):
    h = int(hashlib.md5(seed.encode()).hexdigest(), 16)
    if n == 1:
        return options[h % len(options)]
    idx = sorted(range(len(options)), key=lambda i: (h >> (i * 4)) % 97)
    return [options[i] for i in idx[:n]]


def faq_block(faqs):
    items = "\n".join(
        f"<h3>{html.escape(q)}</h3>\n<p>{a}</p>" for q, a in faqs)
    ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer",
                                "text": re.sub(r"<[^>]+>", "", a)}}
            for q, a in faqs
        ],
    }
    return (f"<h2>Common questions</h2>\n{items}\n"
            '<script type="application/ld+json">'
            + json.dumps(ld, ensure_ascii=False) + "</script>")


def inject(path, content):
    full = os.path.join(ROOT, path)
    s = open(full, encoding="utf-8").read()
    s = re.sub(r"<!-- CONTENT:START -->.*?<!-- CONTENT:END -->\n?", "", s, flags=re.S)
    block = f"<!-- CONTENT:START -->\n{content}\n<!-- CONTENT:END -->\n"
    if "<footer" in s:
        s = s.replace("<footer", block + "<footer", 1)
    else:
        s = s.replace("</body>", block + "</body>", 1)
    open(full, "w", encoding="utf-8").write(s)


WRAP = ('<section style="max-width:820px;margin:0 auto;padding:8px 20px 40px;'
        'text-align:left;line-height:1.65;font-size:17px;color:#2d2d2d;">')
END = "</section>"

# ---------------------------------------------------------------- salary page
SALARY_BODY = WRAP + """
<h1>CNA Salary in California</h1>
<p><strong>The short answer: the typical CNA in California earns $22.90 an hour, or about $47,630 a year full-time.</strong> That's the median from the U.S. Bureau of Labor Statistics (May 2025 data, the most recent available) — half of the state's roughly 110,000 nursing assistants earn more, half earn less. The average runs a little higher, $24.13 an hour, because hospital and Bay Area jobs pull it up.</p>
<p>If you're looking at job postings right now and seeing $19 or $20 an hour, you're not imagining things. The median isn't what most facilities offer a brand-new CNA on day one. Here's how the numbers actually break down, and what moves you from the low end to the high end.</p>

<h2>CNA pay in California at a glance</h2>
<table style="width:100%;border-collapse:collapse;text-align:left;margin:16px 0;">
<tr style="background-color:#f1f1f1;"><th style="padding:10px;border:1px solid #ddd;">Where you fall</th><th style="padding:10px;border:1px solid #ddd;">Hourly</th><th style="padding:10px;border:1px solid #ddd;">Full-time yearly</th></tr>
<tr><td style="padding:10px;border:1px solid #ddd;">Just starting out (bottom 10%)</td><td style="padding:10px;border:1px solid #ddd;">$19.28</td><td style="padding:10px;border:1px solid #ddd;">$40,110</td></tr>
<tr><td style="padding:10px;border:1px solid #ddd;">Lower-middle (25th percentile)</td><td style="padding:10px;border:1px solid #ddd;">$22.04</td><td style="padding:10px;border:1px solid #ddd;">$45,850</td></tr>
<tr><td style="padding:10px;border:1px solid #ddd;"><strong>Median — the middle of the pack</strong></td><td style="padding:10px;border:1px solid #ddd;"><strong>$22.90</strong></td><td style="padding:10px;border:1px solid #ddd;"><strong>$47,630</strong></td></tr>
<tr><td style="padding:10px;border:1px solid #ddd;">Experienced (75th percentile)</td><td style="padding:10px;border:1px solid #ddd;">$26.35</td><td style="padding:10px;border:1px solid #ddd;">$54,800</td></tr>
<tr><td style="padding:10px;border:1px solid #ddd;">Top 10%</td><td style="padding:10px;border:1px solid #ddd;">$29.38+</td><td style="padding:10px;border:1px solid #ddd;">$61,100+</td></tr>
</table>
<p style="font-size:14px;color:#555;">Source: U.S. Bureau of Labor Statistics, Occupational Employment and Wage Statistics, May 2025. Yearly figures assume 40 hours a week, 52 weeks a year, before overtime and shift differentials.</p>
<p>For comparison, the national median for nursing assistants is $42,260 a year, so California pays about 13% above the rest of the country. That helps, though nobody needs to tell you California rent eats a good chunk of the difference.</p>

<h2>What you'll actually see in Southern California postings</h2>
<p>Statewide numbers are a starting point, but what matters is what's on the offer letter. In the Los Angeles area, the median sits close to the state figure — about $47,380 a year across the LA–Long Beach–Anaheim metro — and current postings we track across Los Angeles, Orange, Riverside, San Bernardino, Kern and Ventura counties commonly list CNA roles in the $21 to $25 an hour range, with hospital float-pool and night-shift roles going higher. We recently saw an Orange County float-pool CNA posting at $23.00–$24.07 an hour plus a $6-an-hour float differential, and a $5,000 sign-on bonus on a full-time nights role in Santa Ana. Those aren't every job, but they're a fair picture of where competitive employers are landing.</p>
<p>Skilled nursing facilities tend to be the entry point and often start lower. Hospitals, rehab centers and county health systems usually pay more, but they also ask for experience — six months to a year of CNA work is a common requirement. A lot of CNAs do their first year in a nursing home, then move.</p>

<h2>What actually moves your pay</h2>
<p><strong>The shift you work.</strong> Nights and weekends are where the differentials live. An extra $1 to $3 an hour for NOC shift adds up to roughly $2,000 to $6,000 a year, and per-diem roles often pay a higher hourly rate in exchange for no guaranteed hours or benefits. If your schedule allows it, this is the fastest raise available to most CNAs.</p>
<p><strong>The setting.</strong> Hospitals and specialized rehab units generally out-pay small nursing facilities. Home health and private-duty work varies the most — some agencies pay modestly, while one-on-one private cases can pay well above facility rates.</p>
<p><strong>Experience and reliability.</strong> Facilities are chronically short-staffed, and a CNA who shows up, picks up shifts and is good with difficult residents becomes genuinely hard to replace. That shows up in raises and in who gets offered the better schedule.</p>
<p><strong>Location.</strong> The Bay Area pays the most in the state, which surprises no one. Within Southern California, coastal Orange County and parts of LA tend to post higher than inland areas, though the gap is smaller than the cost-of-living gap.</p>

<h2>How CNA pay compares to the next step up</h2>
<p>Many people treat CNA work as the first rung, and the numbers show why. Licensed vocational nurses (LVNs) in California earn a median of $79,750 a year — about $32,000 more than the CNA median. Registered nurses are at $140,270. CNA experience counts when you apply to LVN programs, and some employers will help pay for school if you stay on staff. If you're weighing whether the CNA certificate is worth it, the honest answer is that the first job pays modestly, but it gets you inside the building where the better-paying roles are.</p>

<h2>Is being a CNA in California worth it?</h2>
<p>It depends what you're comparing it to. Training takes about five to eight weeks in most California programs, far less than almost any other healthcare credential, and demand is steady — California has more nursing assistant jobs than almost any state, and facilities hire year-round. The work itself is physical and personal: bathing, feeding, lifting, turning, and being the person a resident sees most. People who like that part tend to stay and move up. People who only want the paycheck usually burn out within the year, and no hourly rate fixes that.</p>
<p>If you want to see what employers near you are paying right now, <a href="/jobs?role=cna">browse current CNA openings</a> — every listing on HWBZ links straight to the employer's own posting, so the pay range you see is the one they published.</p>
""" + faq_block([
    ("How much does a CNA make an hour in California?",
     "The median is $22.90 an hour, according to the Bureau of Labor Statistics (May 2025). New CNAs often start around $19 to $22 an hour, while experienced CNAs in hospitals or on night shift can earn $26 to $29 or more."),
    ("What is the average CNA salary in California per year?",
     "The average (mean) is $50,190 a year and the median is $47,630 a year for full-time work. The median is the better number to plan around, since a smaller number of high-paying hospital and Bay Area jobs pull the average up."),
    ("Do CNAs get paid more for night shift in California?",
     "Usually, yes. Many facilities add a shift differential for nights, weekends and holidays, commonly $1 to $3 an hour. Per-diem and float-pool roles often pay higher hourly rates as well."),
    ("How long does it take to become a CNA in California?",
     "Most state-approved programs run 160 hours — about five to eight weeks depending on the schedule — followed by the state competency exam. After passing, you're listed on the California nurse aide registry and can start applying."),
    ("Can a CNA make $60,000 a year in California?",
     "Some do. The top 10% of California nursing assistants earn $61,100 or more, typically in hospitals, on night or float-pool shifts, or by picking up overtime and per-diem shifts on top of a full-time role."),
]) + END


def rewrite_salary():
    path = os.path.join(ROOT, "career/cna-salary-california.html")
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<!-- CONTENT:START -->.*?<!-- CONTENT:END -->\n?", "", s, flags=re.S)
    # Replace old templated body between <center> and </center>
    s = re.sub(r"<center>.*?</center>",
               "<!-- CONTENT:START -->\n" + SALARY_BODY + "\n<!-- CONTENT:END -->",
               s, count=1, flags=re.S)
    open(path, "w", encoding="utf-8").write(s)


# ------------------------------------------------------------ career pages
ROLE = {
    "CNA": {
        "slug": "cna", "plural": "CNAs",
        "pay": "$22.90 an hour (about $47,630 a year full-time)",
        "pay_note": "New CNAs often start closer to $19–$22 an hour, and hospital, night-shift and float-pool roles can reach $26–$29 or more.",
        "day": [
            "Most of the job is hands-on and personal: helping residents bathe, dress, eat and move safely, taking vitals, and reporting changes to the nurse. You're the person who sees the resident most, which means you often notice first when something's off.",
            "Expect a full assignment and a lot of time on your feet. The work is bathing, feeding, toileting, turning and transferring people who can't do those things alone — physical, repetitive, and genuinely needed every single shift.",
            "CNAs handle the daily care that keeps a unit running: morning care, meals, vitals, answering call lights, and keeping residents clean, comfortable and safe. It's not glamorous, and residents remember the aides who treat them with patience.",
        ],
        "settings": "skilled nursing facilities, rehab centers, hospitals and home health agencies",
        "req": "a California CNA certificate — a state-approved training program (160 hours) and the state competency exam — plus a listing on the nurse aide registry",
        "faq": [
            ("How much do CNA jobs in {city} pay?",
             "Across California the median CNA wage is $22.90 an hour, about $47,630 a year full-time (Bureau of Labor Statistics, May 2025). Postings around {city} vary by setting — nursing facilities tend to start lower, while hospitals and night-shift roles pay more. Each listing on HWBZ links to the employer's own posting, so check the range they published."),
            ("Do I need experience to get hired as a CNA in {city}?",
             "Not always. Skilled nursing facilities regularly hire new graduates, and that's where most CNAs get their first year in. Hospitals usually ask for six months to a year of experience, so many people start in a nursing home and move over later."),
            ("What shifts do CNAs work?",
             "Most facilities run 8-hour shifts (days, evenings, nights) and some hospitals run 12s. Nights and weekends often pay a differential, and per-diem roles pay a higher hourly rate if you can be flexible."),
            ("How long does CNA training take in California?",
             "State-approved programs are 160 hours, which works out to roughly five to eight weeks depending on whether you go full-time, evenings or weekends. After that you take the state exam and get listed on the registry."),
            ("Is there demand for CNAs in {city}?",
             "Yes — California employs about 110,000 nursing assistants, more than almost any state, and facilities hire year-round because turnover is high and the resident population keeps growing. A reliable CNA rarely stays unemployed for long."),
            ("Can CNA work lead to becoming an LVN or RN?",
             "That's the path many people take. LVNs in California earn a median of about $79,750 a year, and CNA experience strengthens an LVN or nursing school application. Some employers also help with tuition if you stay on staff."),
        ],
    },
    "LVN": {
        "slug": "lvn", "plural": "LVNs",
        "pay": "$38.34 an hour (about $79,750 a year full-time)",
        "pay_note": "Clinic and outpatient roles sometimes start lower, while home health private-duty and hospital roles can pay well above the median.",
        "day": [
            "LVNs handle much of the direct nursing care on a unit: passing medications, wound care, monitoring residents or patients, charting, and keeping the RN and physician in the loop when something changes. In many skilled nursing facilities, the LVN is the nurse residents and families actually deal with day to day.",
            "The work mixes clinical tasks with a lot of coordination — meds, treatments, assessments, documentation, and answering for your hall or your patient panel. It's a step up in responsibility from CNA work, and the pay reflects that.",
            "Depending on the setting, your day might be a med pass and treatments for a hall of residents, a clinic schedule of patients, or one-on-one care in someone's home. The license travels well between all three.",
        ],
        "settings": "skilled nursing facilities, clinics, home health and private-duty cases, and some hospitals",
        "req": "a California LVN license from the Board of Vocational Nursing and Psychiatric Technicians; IV therapy certification opens up more roles",
        "faq": [
            ("How much do LVN jobs in {city} pay?",
             "The median LVN wage in California is $38.34 an hour, about $79,750 a year full-time (Bureau of Labor Statistics, May 2025). Home health private-duty and hospital roles around {city} can pay more; small clinics sometimes start lower. Check each employer's posting for their published range."),
            ("Where do LVNs work in {city}?",
             "Mostly skilled nursing facilities, outpatient clinics, and home health. Private-duty home cases — one patient, in their home — are a growing share of LVN work in Southern California and often offer steadier schedules."),
            ("Do LVNs need IV certification in California?",
             "Not for every job, but it helps. Many facilities prefer or require IV therapy certification, and having it makes you eligible for more roles and sometimes better pay."),
            ("What shifts are available for LVNs?",
             "All of them. Facilities run days, evenings and nights; clinics are mostly weekday business hours; home health cases can be 8- or 12-hour shifts, days or nights. Night and weekend differentials apply in facility roles."),
            ("Is LVN a good step toward becoming an RN?",
             "For many people, yes. LVN-to-RN bridge programs exist across California, and working as an LVN while you study is common. The experience also makes nursing school clinicals a lot less intimidating."),
        ],
    },
    "Caregiver": {
        "slug": "caregiver", "plural": "caregivers",
        "pay": "around $18–$22 an hour with most Southern California agencies",
        "pay_note": "The official state median for home health and personal care aides is $16.50 an hour, but that figure is dragged down by minimum-wage IHSS work — agency and private-duty postings around here usually list more.",
        "day": [
            "Caregiving is one-on-one work: helping someone bathe, dress, prepare meals, keep the house in order, get to appointments, and stay safe at home. Some clients need a few hours a week; others need around-the-clock care. The relationship is the job as much as the tasks are.",
            "No two clients are alike. One might need help after a hospital stay for a few weeks; another might be a long-term client with dementia whose family relies on you completely. Reliability and patience matter more than any certificate.",
            "Most caregiver work happens in private homes and assisted living communities. You're helping with daily life — meals, mobility, hygiene, companionship — and giving families peace of mind that someone trustworthy is there.",
        ],
        "settings": "home care agencies, assisted living and memory care communities, and private-duty cases",
        "req": "no state license for most caregiver roles, though home care organizations require registration as a Home Care Aide with the state, plus a background check",
        "faq": [
            ("How much do caregiver jobs in {city} pay?",
             "Agency postings in Southern California commonly list $18 to $22 an hour, with overnight, weekend and live-in cases sometimes paying more. The state median for home health and personal care aides is $16.50 an hour, but that includes a lot of minimum-wage IHSS work, so local agency rates are the better guide."),
            ("Do I need a certificate to work as a caregiver in {city}?",
             "Usually not. Most agencies hire based on experience, references and a background check, and home care organizations register you as a Home Care Aide with the state. A CNA certificate can open higher-paying cases, but it isn't required to start."),
            ("What hours do caregivers work?",
             "It varies more than almost any healthcare job — a few hours a day with one client, full-time with another, overnights, weekends, or live-in arrangements. Agencies match you to cases, so be clear about the hours you actually want."),
            ("Is caregiver experience good preparation for CNA work?",
             "Yes. Families and facilities both value it, and you'll already know whether you like the personal side of care before paying for CNA training. Many CNAs started as caregivers."),
            ("Do agencies provide training?",
             "Most provide orientation and some ongoing training, especially for dementia care. If an agency offers paid training and certification support, that's worth weighing alongside the hourly rate."),
        ],
    },
}

LEGACY = {
    "Telemarketer": "outbound and inbound calling roles",
    "Makeup Artist": "salons, studios, events and retail beauty counters",
    "Window Tint Installer": "auto shops and film installation businesses",
    "Entry Level Video Game Designer": "game studios and interactive media teams",
    "Entry Level Digital Marketing Specialist": "agencies and in-house marketing teams",
    "Ecommerce/Website Manager - Entry Level": "online retailers and small businesses selling on the web",
    "Sales for Design/Marketing Agency": "design and marketing agencies building their client base",
    "Web Design Sales": "web design firms and digital agencies",
}

INTROS = [
    "If you're looking for {role} work in {city}, you're in a decent market for it. Employers across Southern California hire for this role year-round, and {city} is no exception.",
    "{city} employers are hiring {plural} right now, and the postings change every week. Here's what the work looks like, what it pays, and how to put yourself in a good position to get hired.",
    "Thinking about {role} work in {city}? It's worth knowing what the job actually involves and what local employers expect before you start applying.",
    "There's steady demand for {plural} in and around {city}. Below is a plain-English look at the role, the pay, and the fastest way to get your application in front of the right people.",
]

CLOSERS = [
    "New listings are added to HWBZ every other day, and every one links straight to the employer's own posting — no middleman, no recycled ads. <a href=\"/jobs?role={slug}\">See current {role} openings</a>, or <a href=\"/apply\">post your resume</a> so employers can find you.",
    "The fastest way to see what's open right now is the <a href=\"/jobs?role={slug}\">current {role} listings</a> — each one goes directly to the employer's page. If nothing fits today, <a href=\"/apply\">post your resume</a> and check back; new roles land every other day.",
    "Ready to apply? <a href=\"/jobs?role={slug}\">Browse {role} openings</a> and apply directly with the employer. Posting your resume on HWBZ also puts you in front of local employers who search here first.",
]


def career_content(role, city, path):
    seed = path
    if role in ROLE:
        r = ROLE[role]
        intro = pick(seed + "i", INTROS).format(role=role, city=city, plural=r["plural"])
        day = pick(seed + "d", r["day"])
        closer = pick(seed + "c", CLOSERS).format(role=role, slug=r["slug"])
        faqs = [(q.format(city=city), a.format(city=city))
                for q, a in pick(seed + "f", r["faq"], n=4)]
        salary_link = ('<p>Want the full picture on pay? See our '
                       '<a href="/career/cna-salary-california.html">California CNA salary guide</a>.</p>'
                       if role == "CNA" else
                       '<p>Compare pay across roles on our '
                       '<a href="/career-salaries">California healthcare salaries page</a>.</p>')
        body = f"""{WRAP}
<h2>{role} jobs in {city}: what to know before you apply</h2>
<p>{intro}</p>
<h2>What the work actually looks like</h2>
<p>{day}</p>
<p>In {city} and the surrounding area, most {role} roles are with {r['settings']}. Schedules range from full-time and part-time to per-diem, so there's usually something that fits around school, family, or another job.</p>
<h2>What it pays</h2>
<p>In California, {r['plural']} earn {r['pay']}. {r['pay_note']} The exact offer depends on the setting, your experience, and the shift — nights and weekends usually pay extra.</p>
{salary_link}
<h2>What employers ask for</h2>
<p>You'll need {r['req']}. Beyond the paperwork, the things that get people hired and kept are unglamorous: showing up on time, being kind under pressure, and communicating clearly with nurses, clients and families. Facilities talk to each other, and a good reputation travels.</p>
<p>{closer}</p>
{faq_block(faqs)}
{END}"""
        return body
    # Legacy / non-healthcare roles: honest, lighter content, no invented stats
    setting = LEGACY.get(role, "local employers")
    intro = pick(seed + "i", INTROS).format(role=role, city=city, plural=role + "s")
    faqs = [
        (f"How do I find {role} jobs in {city}?",
         f"Start with the current listings on HWBZ — every posting links directly to the employer's own page, so you apply with them, not through a middleman. New roles are added every other day."),
        (f"What experience do {role} employers in {city} look for?",
         "It depends on the employer, but reliability, communication skills and any hands-on experience in the field count for a lot. Entry-level postings usually train the right person."),
        ("How often are new jobs posted?",
         "HWBZ refreshes listings every other day from employers across Southern California, and removes postings that have closed, so what you see is what's actually open."),
    ]
    return f"""{WRAP}
<h2>{role} jobs in {city}</h2>
<p>{intro}</p>
<p>Most {role} openings around {city} are with {setting}. Pay and schedules vary by employer, so read each posting closely — the listings on HWBZ link straight to the employer's own page, where the details they publish are the details that count.</p>
<p>A short, specific application beats a long generic one. Mention any relevant experience, the hours you can work, and why this employer caught your eye. Then follow up once, politely, if you haven't heard back in a week.</p>
<p><a href="/jobs?q={html.escape(role.split(' - ')[0])}">See current {role} openings</a>, or <a href="/apply">post your resume</a> so local employers can find you.</p>
{faq_block(faqs)}
{END}"""


# -------------------------------------------------------------- main pages
MAIN_CONTENT = {
    "index.html": WRAP + """
<h2>Healthcare jobs across Southern California, updated every other day</h2>
<p>HWBZ Staffing lists live openings for caregivers, CNAs, LVNs, resident assistants, patient transporters and medical receptionists across Los Angeles, Orange, Riverside, San Bernardino, Kern and Ventura counties. Every listing links straight to the employer's own posting — when you click apply, you're applying with them, not handing your resume to a middleman.</p>
<p>We refresh the board every other day: new postings go up, closed ones come down. That sounds basic, but anyone who has job-hunted lately knows how many sites leave dead listings up for months. If it's on HWBZ, it was open when we checked.</p>
<h2>What kind of work is on here?</h2>
<p>Mostly the roles that keep healthcare running: <a href="/jobs?role=caregiver">caregivers</a> helping people at home, <a href="/jobs?role=cna">CNAs</a> in nursing facilities and hospitals, <a href="/jobs?role=lvn">LVNs</a> in facilities, clinics and private-duty home cases, plus <a href="/jobs?role=resident-assistant">resident assistants</a>, <a href="/jobs?role=patient-transporter">patient transporters</a> and <a href="/jobs?role=medical-receptionist">medical receptionists</a>. Full-time, part-time and per-diem shifts all show up, so there's usually something that fits around school or family.</p>
<p>Not sure what a role pays? Start with our <a href="/career/cna-salary-california.html">California CNA salary guide</a> or the <a href="/career-salaries">healthcare salaries page</a> — real Bureau of Labor Statistics numbers, not guesses.</p>
""" + faq_block([
        ("How often are jobs updated on HWBZ Staffing?",
         "Every other day. We check employer career pages across six Southern California counties, add new postings, and remove listings that have closed."),
        ("Do I apply through HWBZ or with the employer?",
         "Directly with the employer. Every listing links to the employer's own job posting, so your application goes straight to the people doing the hiring."),
        ("What areas does HWBZ cover?",
         "Los Angeles, Orange, Riverside, San Bernardino, Kern and Ventura counties — from Bakersfield and Oxnard down through the Inland Empire."),
        ("I'm an employer. How do I post a job?",
         "Head to the Post a Job page and add your listing. Healthcare employers across Southern California use HWBZ to reach caregivers, CNAs, LVNs and support staff."),
    ]) + END,
    "jobs.html": WRAP + """
<h2>About these listings</h2>
<p>Every job on this page comes from an employer's own career page — hospitals, skilled nursing facilities, rehab centers, home care agencies and county health systems across Los Angeles, Orange, Riverside, San Bernardino, Kern and Ventura counties. We check for new postings every other day and take down listings that have closed, so you're not wasting applications on jobs that no longer exist.</p>
<p>Use the filters to narrow by role, county, job type or how recently the job was posted. When you find one you like, Apply Now takes you to the employer's posting to apply directly with them.</p>
<p>Wondering what a role should pay before you apply? Our <a href="/career/cna-salary-california.html">California CNA salary guide</a> and <a href="/career-salaries">healthcare salaries page</a> break down real pay ranges so you can spot a fair offer.</p>
""" + faq_block([
        ("How often are these job listings updated?",
         "Every other day. New employer postings are added and closed listings are removed, so the board reflects what's actually open."),
        ("Where do these jobs come from?",
         "Employers' own career pages — hospitals, nursing facilities, rehab centers, home care agencies and county health departments in six Southern California counties. We don't scrape the big job boards."),
        ("Do I need an account to apply?",
         "No. Click Apply Now on any listing and you'll go straight to the employer's posting to apply with them directly."),
    ]) + END,
    "career-salaries.html": WRAP + """
<h2>What healthcare roles actually pay in California</h2>
<p>Salary sites love to quote the highest number they can find. We'd rather give you the middle of the road — the median, where half of workers earn more and half earn less — from the U.S. Bureau of Labor Statistics (May 2025, the latest available).</p>
<table style="width:100%;border-collapse:collapse;text-align:left;margin:16px 0;">
<tr style="background-color:#f1f1f1;"><th style="padding:10px;border:1px solid #ddd;">Role</th><th style="padding:10px;border:1px solid #ddd;">Median hourly</th><th style="padding:10px;border:1px solid #ddd;">Median yearly (full-time)</th></tr>
<tr><td style="padding:10px;border:1px solid #ddd;">Caregiver (home health &amp; personal care aide)</td><td style="padding:10px;border:1px solid #ddd;">$16.50*</td><td style="padding:10px;border:1px solid #ddd;">$34,320*</td></tr>
<tr><td style="padding:10px;border:1px solid #ddd;">CNA (nursing assistant)</td><td style="padding:10px;border:1px solid #ddd;">$22.90</td><td style="padding:10px;border:1px solid #ddd;">$47,630</td></tr>
<tr><td style="padding:10px;border:1px solid #ddd;">LVN (licensed vocational nurse)</td><td style="padding:10px;border:1px solid #ddd;">$38.34</td><td style="padding:10px;border:1px solid #ddd;">$79,750</td></tr>
</table>
<p style="font-size:14px;color:#555;">*The caregiver median includes a large amount of minimum-wage IHSS work. Agency and private-duty caregiver postings in Southern California commonly list $18–$22 an hour. Source: BLS Occupational Employment and Wage Statistics, May 2025.</p>
<p>The pattern is the career ladder in one table: caregiver work gets you in the door with no license, a CNA certificate (about five to eight weeks of training) moves you into facility and hospital roles, and an LVN license roughly doubles caregiver pay. Plenty of people climb it one step at a time while working.</p>
<p>For the full breakdown — entry-level versus experienced, night-shift differentials, and what Southern California postings actually list — read our <a href="/career/cna-salary-california.html">California CNA salary guide</a>. Then <a href="/jobs">see who's hiring</a> and compare the offers yourself.</p>
""" + faq_block([
        ("How much does a CNA make in California?",
         "The median is $22.90 an hour, about $47,630 a year full-time. New CNAs often start at $19–$22 an hour; experienced CNAs in hospitals or on night shift can earn $26–$29 or more."),
        ("How much do caregivers make in Southern California?",
         "Agency postings commonly list $18 to $22 an hour. The official state median for home health and personal care aides is $16.50, but that figure includes a lot of minimum-wage IHSS work."),
        ("Is it worth going from CNA to LVN?",
         "Financially, usually yes: LVNs in California earn a median of about $79,750 a year, roughly $32,000 more than the CNA median. Many people work as CNAs while completing LVN training."),
    ]) + END,
    "candidates.html": WRAP + """
<h2>Finding healthcare work without the runaround</h2>
<p>If you've applied through the big job boards lately, you know the drill: the same listing reposted for months, applications disappearing into a void, and "urgently hiring" jobs that closed in spring. HWBZ works differently. We pull listings directly from employer career pages across six Southern California counties, refresh them every other day, and remove the ones that have closed.</p>
<p>Whether you're a caregiver looking for steady cases, a new CNA hunting for your first facility job, or an LVN ready for a better schedule, start with the <a href="/jobs">current openings</a> and apply directly with the employer. <a href="/apply">Posting your resume</a> also helps local employers find you when a role opens up.</p>
<p>One honest tip from watching this market: reliability is a superpower in healthcare hiring. Facilities lose people constantly to no-shows. Showing up on time, answering your phone, and following up once after applying puts you ahead of most of the pile.</p>
""" + faq_block([
        ("Do I need experience to get a healthcare job?",
         "Not for every role. Caregiver agencies and skilled nursing facilities regularly hire people who are new, as long as you're reliable and pass a background check. Hospitals usually want six months to a year of experience."),
        ("How do I apply for a job on HWBZ?",
         "Click Apply Now on any listing and you'll go to the employer's own posting to apply directly. No account needed."),
        ("What if nothing fits today?",
         "Post your resume and check back — new listings are added every other day, and closed ones are removed so the board stays current."),
    ]) + END,
    "hire.html": WRAP + """
<h2>Hire caregivers, CNAs, LVNs and healthcare support staff</h2>
<p>Every facility manager in Southern California knows the math: an unfilled shift costs more than the hire would. HWBZ Staffing puts your openings in front of caregivers, CNAs, LVNs, resident assistants, patient transporters and medical receptionists across Los Angeles, Orange, Riverside, San Bernardino, Kern and Ventura counties — people actively looking for healthcare work near them.</p>
<p>Post your role with the details candidates actually decide on: the pay range, the shift, the schedule, and what the work really involves. Listings that state pay get noticeably more applications than "competitive salary" ever will, especially for night and weekend shifts.</p>
<p><a href="/add-job">Post a job</a> to get started, or <a href="/contact">contact us</a> if you're hiring for multiple roles or locations.</p>
""" + faq_block([
        ("What roles can I hire for on HWBZ?",
         "Caregivers, CNAs, LVNs, resident assistants, patient transporters, medical receptionists and other healthcare support roles across six Southern California counties."),
        ("What should I include in my job posting?",
         "Pay range, shift and schedule, location, required certifications, and an honest description of the work. Postings that state pay and schedule upfront get more and better applications."),
        ("How do candidates apply?",
         "Candidates apply directly with you through your posting, so applications land with your team — no middleman holding resumes hostage."),
    ]) + END,
    "career/browse-jobs-in-california.html": WRAP + """
<h2>Healthcare jobs by city, across California</h2>
<p>Pick your city to see what caregiver, CNA and LVN work looks like there — what the job involves, what it pays in California, and what local employers ask for. Then jump to the <a href="/jobs">live listings</a> to see who's hiring right now; we refresh them every other day and remove postings that have closed.</p>
<p>Not sure where to start? If you're new to healthcare, caregiver roles usually need no license, and CNA training takes about five to eight weeks. Our <a href="/career/cna-salary-california.html">California CNA salary guide</a> breaks down the pay honestly, and the <a href="/career-salaries">salaries page</a> compares roles side by side.</p>
""" + faq_block([
        ("Which healthcare roles are hiring in California?",
         "Caregivers, CNAs and LVNs are in steady demand statewide, along with resident assistants, patient transporters and medical receptionists. Facilities hire year-round because turnover is high and the patient population keeps growing."),
        ("How do I apply for a job near me?",
         "Open your city's page to learn about the role, then browse the live listings and apply directly with the employer. Every HWBZ listing links to the employer's own posting."),
    ]) + END,
}


def main():
    done = []
    rewrite_salary()
    done.append("career/cna-salary-california.html")
    for path, content in MAIN_CONTENT.items():
        inject(path, content)
        done.append(path)
    career_dir = os.path.join(ROOT, "career")
    for name in sorted(os.listdir(career_dir)):
        path = f"career/{name}"
        if not name.endswith(".html") or name == ".html" or path in done:
            continue
        s = open(os.path.join(ROOT, path), encoding="utf-8").read()
        m = re.search(r"<title>(.+?) Jobs in (.+?), CA", s)
        if not m:
            print("SKIP:", path)
            continue
        inject(path, career_content(m.group(1).strip(), m.group(2).strip(), path))
        done.append(path)
    print("content added to", len(done), "pages")
    manifest = os.path.join(ROOT, "..", "goals", "hwbz-county-job-listings-monitor",
                            "hidden_files", "push-paths-seo-content.bin")
    # Push everything the SEO pass touched: all pages + sitemap + robots + scripts
    pages = [f for f in os.listdir(ROOT) if f.endswith(".html")] + \
            [f"career/{f}" for f in os.listdir(career_dir)
             if f.endswith(".html") and f != ".html"]
    paths = pages + ["sitemap.xml", "robots.txt",
                     "scripts/apply_seo.py", "scripts/apply_content.py"]
    with open(manifest, "wb") as f:
        f.write(("\0".join(paths) + "\0").encode())
    print("push manifest:", len(paths), "files")


if __name__ == "__main__":
    main()
