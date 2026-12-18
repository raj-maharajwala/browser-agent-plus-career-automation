#!/usr/bin/env python3
"""
discover_jobs.py (v2)
Pull India data-engineering jobs from LinkedIn via Apify for your 448 companies.
Filters: title include/exclude, level 4+ titles, talent-pool/clearance postings,
last 15 days (calendar-day cutoff), years-of-experience (MAX_YEARS),
optional applied.json skip list. Dedupes by company + normalized title, newest first.

Setup:  pip install apify-client
        put APIFY_TOKEN in config/.env
Run:    python discover_jobs.py --test     (1 Apify run, a few cents)
        python discover_jobs.py            (full run)
Output: jobs_dedup.csv (freshest first), jobs_raw.json
Optional: applied.json = [{"company": "...", "title": "..."}] to skip jobs already applied to.
"""
import os, re, sys, csv, json
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from apify_client import ApifyClient

from config_loader import PROGRESS, apify_token

ACTOR = "valig/linkedin-jobs-scraper"
LOCATION = "India"
DAYS = 15
COMPANY_CHUNK = 25    # companies per Apify run
LIMIT_PER_RUN = 100   # max jobs per Apify run (one keyword x one company chunk)
WORKERS = 4
TEST = "--test" in sys.argv
MAX_YEARS = 4
DEDUPE_BY_DESCRIPTION = False
APPLIED_FILE = "applied.json"

COMPANY_IDS = "1586,1028,3185,1009,1441,1855,1033,165158,1900,2041,2467,74126343,1035,1905,11130470,1419,1063,1115,1304385,1472,1767,1835,2497653,2748,3102,1207,1235,1382,1382996,1483,15259345,15564,162750,163025,165033,1663,1680,2213,2646,497017,10043614,10205,1068,1088,1123,11273203,11448,1167475,1277,13476,1371,1397,1481,1497,157329,15824333,164711,1773,1815218,2135371,2157,2272,2449,2534,30086,3015,3081,3147,3334,3477522,3608,3653845,3678,3695,3780,407222,4680,4764,5107,6387,6547,8086,100040442,1001,10051,10091,1015,1016,10198247,1025,10262473,10378892,10454372,10483232,104873,10489311,1052,1053,10564,10607739,10634,1067,10685546,107854,10795459,10812092,10858065,10890670,1096648,1100944,1103,1116,11169,11193683,1122260,11292182,11606,11741116,11777511,11834,1185,1214,1241,125999,1262,1269,1284,1292,1319,13336409,13421,1344,135579,1384,13856,1392,1412,14164,1426,1431,1449,14578,1463,1468,1480,1482,14840050,1508,1511,1512,1523,1523656,15245628,15248569,1526,15283,1534,15434,1557409,156294,157115,15721,157261,157328,1612,16222719,162322,162444,162479,163056,163225,163347,163513,163578,163640,163667,163993,164006,164197,164798,164860,165308,165370,165374,165586,165944,166328,166377,166572,1666,166880,1669,1689,1691,1694,1703,17105,1720,1760,1771432,1784,17899533,1792,17998520,18066347,18199023,18353074,18394014,1841,18424078,18464083,1852,18613,1879,18996708,1904,1935,1958316,19784,2017,2018,20226,2029,204770,2068,20708,207470,2078,2114,2155,2162,2190,2192,2217,222879,2247,22688,2271,2279,22849,2311,2316358,2319,2371,2372885,2380,2457,2467378,2470,2498,25009018,25168,2536405,2562,2576548,2609253,2622,2672915,2677,26932,27013394,2722,2751,2753,2770554,277579,2780388,2784733,279565,28044,28118235,2820918,2822,28510338,2857634,28662821,2873,2886771,2906528,2912258,2934,29352,2936694,3012,3013,3032,3039,3072,309694,3110635,3123,3127,315817,3175,3211357,3264,3282,33191891,33258314,3364,33740,3398,3409,3439,3450,349297,35298,3553544,3600,3625,3626,3643,36649,3690,3738695,37405727,3762,3767529,3789,3807153,3812750,3839570,3894,3959849,3961,3997,400528,4057,4059,40653509,4066,40745219,4128,414478,4156,4167,4207,42221,4255,4334,4494,4561,4591,4674,4713,4781,48433,4857,4884,4914,4928,5013440,5045,5121,5125,5128,5141650,51670996,52730,5323727,5343,53813816,5390798,53976,5458,5553,56657,5666,5667,58021,58552472,58991,5992,602126,61058164,635835,63918870,6414,6436301,6440,6536,6579038,6592,66919181,67719194,68313053,6866,6867,687229,68889553,697992,7027,7032,70904927,73234923,735085,7361,7396,7412,7463,7513,7602597,7783,7834,783611,784652,7851,79076800,79717497,7973570,79994924,80001308,80069,80086817,80717253,8074624,8100,8105,81527214,8211,8221,82385765,8239496,82487851,83061361,8459,85645770,87089640,8794,88007673,8805,8869,89685563,90435599,91531417,91610647,93601648,9391198,94273421,95050638,9561,96366777,96436171,9652,9667815,9703,9752,983286".split(",")

# LinkedIn company ids to leave out of a run.
SKIP_COMPANY_IDS = set()
COMPANY_IDS = [c for c in COMPANY_IDS if c not in SKIP_COMPANY_IDS]

KEYWORDS = ["Data Engineer",          # ACTIVE (testing)
            "Analytics Engineer",     # ACTIVE (testing)
            # "Data Platform Engineer",  # commented out while testing keywords
            # "Data Warehouse",          # commented out while testing keywords
            # "ETL",                     # commented out while testing keywords
            # "ELT",                     # commented out while testing keywords
            # "Data Pipeline",           # commented out while testing keywords
            ]

INCLUDE = re.compile(r"(data engineer|analytics engineer|data platform|data warehouse|"
                     r"\betl\b|\belt\b|data pipeline|data engineering)", re.I)

EXCLUDE_WORDS = ["Internship", "Co-op", "Intern", "Lead", "Principal", "Manager", "Director",
                 "Staff", "Senior", "Sr.", "Head", "VP", "Chief", "Software Engineer",
                 "Researcher", "Tutor"]
EXTRA_EXCLUDE = ["Distinguished", "Fellow", "Vice President"]
_all = EXCLUDE_WORDS + EXTRA_EXCLUDE
EXCLUDE = re.compile(r"(?<![\w])(" + "|".join(re.escape(w) for w in _all) + r")(?![\w])", re.I)
ACTOR_EXCLUDE = [w.rstrip(".") for w in EXCLUDE_WORDS]

LEVEL = re.compile(r"\b(?:engineer|developer)\s*(?:[4-9]|IV|V|VI)\b", re.I)
NOT_A_JOB = re.compile(r"talent (community|network|pool)|future opportunit|general application", re.I)
CLEARANCE = re.compile(r"clearance|ts/sci|top secret|\bsecret\b|polygraph", re.I)
REQ_START = re.compile(r"(basic|minimum|required|must[- ]have)\s+(qualifications|requirements)|"
                       r"what you.{0,3}ll need|requirements", re.I)
PREF_START = re.compile(r"preferred|nice to have|bonus|plus", re.I)
YEARS = re.compile(r"(\d+)\+?\s*(?:-\s*\d+\s*)?years?", re.I)


def norm_title(t):
    t = re.sub(r"\s+", " ", t.strip().lower())
    return re.sub(r"\s*[-–]\s*\d+$", "", t)


def parse_posted(j):
    now = datetime.now(timezone.utc)
    t = (j.get("postedTimeAgo") or "").lower()
    if re.search(r"just now|minute|hour", t):
        m = re.search(r"(\d+)\s*(minute|hour)", t)
        if not m:
            return now
        return now - timedelta(**{m.group(2) + "s": int(m.group(1))})
    pd = j.get("postedDate")
    if pd:
        try:
            d = datetime.fromisoformat(str(pd).replace("Z", "+00:00"))
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    m = re.search(r"(\d+)\s*(day|week|month)", t)
    if m:
        n, unit = int(m.group(1)), m.group(2)
        return now - (timedelta(days=30 * n) if unit == "month" else timedelta(**{unit + "s": n}))
    return None


def required_years(desc):
    """Largest years figure in the required-qualifications section; else smallest overall."""
    desc = desc or ""
    m = REQ_START.search(desc)
    if m:
        sec = desc[m.end():]
        p = PREF_START.search(sec)
        sec = sec[:p.start()] if p else sec[:2500]
        ys = [int(n) for n in YEARS.findall(sec) if int(n) <= 15]
        if ys:
            return max(ys)
    ys = [int(n) for n in YEARS.findall(desc) if int(n) <= 15]
    return min(ys) if ys else None


def run_one(client, kw, chunk):
    run = client.actor(ACTOR).call(run_input={
        "keywords": kw, "location": LOCATION, "datePosted": "r2592000",
        "companyId": chunk, "limit": LIMIT_PER_RUN, "titleExclude": ACTOR_EXCLUDE})
    return list(client.dataset(run.default_dataset_id).iterate_items())


def load_applied():
    if not os.path.exists(APPLIED_FILE):
        return set()
    return {(a["company"].strip().lower(), norm_title(a["title"])) for a in json.load(open(APPLIED_FILE))}


def filter_and_group(raw, now=None):
    now = now or datetime.now(timezone.utc)
    cutoff = (now - timedelta(days=DAYS)).replace(hour=0, minute=0, second=0, microsecond=0)
    applied, seen_ids, keep = load_applied(), set(), []
    stats = {"dup_id": 0, "title": 0, "level": 0, "not_a_job": 0, "clearance": 0,
             "old": 0, "years": 0, "applied": 0}
    for j in raw:
        jid, t = j.get("id"), (j.get("title") or "").strip()
        if jid in seen_ids or not t:
            stats["dup_id"] += 1
            continue
        seen_ids.add(jid)
        if EXCLUDE.search(t) or not INCLUDE.search(t):
            stats["title"] += 1
            continue
        if LEVEL.search(t):
            stats["level"] += 1
            continue
        if NOT_A_JOB.search(t):
            stats["not_a_job"] += 1
            continue
        if CLEARANCE.search(t):
            stats["clearance"] += 1
            continue
        when = parse_posted(j)
        if when and when < cutoff:
            stats["old"] += 1
            continue
        ry = required_years(j.get("description"))
        if MAX_YEARS and ry is not None and ry > MAX_YEARS:
            stats["years"] += 1
            continue
        if ((j.get("companyName") or "").strip().lower(), norm_title(t)) in applied:
            stats["applied"] += 1
            continue
        j["_when"], j["_years"] = when, ry
        keep.append(j)

    groups = {}
    for j in keep:
        key = [re.sub(r"\s+", " ", (j.get("companyName") or "").lower()), norm_title(j["title"])]
        if DEDUPE_BY_DESCRIPTION:
            key.append((j.get("description") or "")[:1500])
        groups.setdefault(tuple(key), []).append(j)

    floor = datetime(1970, 1, 1, tzinfo=timezone.utc)
    rows = []
    for g in groups.values():
        g.sort(key=lambda x: x["_when"] or floor, reverse=True)
        top = g[0]
        locs = sorted({x.get("location") or "" for x in g if x.get("location")})
        rows.append({
            "company": top.get("companyName"), "title": top["title"],
            "posted": top.get("postedTimeAgo"),
            "posted_at": top["_when"].strftime("%Y-%m-%d %H:%M") if top["_when"] else "",
            "n_postings": len(g), "locations": " | ".join(locs),
            "required_years": top["_years"] if top["_years"] is not None else "",
            "experience_level": top.get("experienceLevel"),
            "url": top.get("url"), "all_urls": " ".join(x.get("url", "") for x in g),
            "_sort": top["_when"] or floor})
    rows.sort(key=lambda r: r["_sort"], reverse=True)
    for r in rows:
        r.pop("_sort")
    return rows, stats, len(keep)


JOB_ID_RE = re.compile(r"(\d{8,})(?=[/?#]|$)")


def normalize_job_row(r):
    """Canonical LinkedIn URL from numeric job id; slug URLs from the scraper can be stale/mangled."""
    raw = (r.get("url") or "").strip()
    m = JOB_ID_RE.search(raw.split("?")[0].rstrip("/"))
    if m:
        jid = m.group(1)
        slug = raw.split("/jobs/view/")[-1].split("?")[0].strip("/")
        slug = "" if slug == jid else re.sub(r"-?%s$" % jid, "", slug)
        r["job_id"] = jid
        r["slug"] = r.get("slug") or slug
        r["url"] = "https://www.linkedin.com/jobs/view/%s/" % jid
    else:
        r.setdefault("job_id", "")
        r.setdefault("slug", "")
    return r


def merge_with_existing(new_rows, cols, path="jobs_dedup.csv"):
    """Keep every row already in jobs_dedup.csv; only add genuinely new company+title rows."""
    if not os.path.exists(path):
        return new_rows
    with open(path, newline="", encoding="utf-8") as f:
        old = list(csv.DictReader(f))
    key = lambda r: ((r.get("company") or "").strip().lower(), norm_title(r.get("title") or ""))
    seen = {key(r) for r in old}
    added = [r for r in new_rows if key(r) not in seen]
    merged = old + added
    merged.sort(key=lambda r: r.get("posted_at") or "", reverse=True)
    print(f"existing rows kept={len(old)} new rows added={len(added)} total={len(merged)}")
    return merged


def main():
    os.chdir(PROGRESS)  # inputs and outputs are relative to the progress folder
    client = ApifyClient(apify_token())
    chunks = [COMPANY_IDS[i:i + COMPANY_CHUNK] for i in range(0, len(COMPANY_IDS), COMPANY_CHUNK)]
    kws = KEYWORDS[:1] if TEST else KEYWORDS
    chunks = chunks[:1] if TEST else chunks
    tasks = [(k, c) for k in kws for c in chunks]
    print(f"{len(tasks)} Apify runs; worst-case cost ~${len(tasks) * LIMIT_PER_RUN * 0.0004 + len(tasks) * 0.001:.2f}")

    raw = []
    with ThreadPoolExecutor(WORKERS) as ex:
        futs = {ex.submit(run_one, client, k, c): (k, len(c)) for k, c in tasks}
        for f in as_completed(futs):
            try:
                items = f.result()
                raw += items
                print("done", futs[f], len(items), "items")
            except Exception as e:
                print("FAILED", futs[f], e)
    json.dump(raw, open("jobs_raw.json", "w"), indent=1, default=str)

    rows, stats, kept = filter_and_group(raw)
    cols = ["company", "title", "posted", "posted_at", "n_postings", "locations",
            "required_years", "experience_level", "url", "all_urls", "job_id", "slug"]
    rows = [normalize_job_row(r) for r in merge_with_existing(rows, cols)]
    with open("jobs_dedup.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print("dropped:", stats)
    print(f"raw={len(raw)} kept={kept} unique company+title={len(rows)} -> jobs_dedup.csv")


if __name__ == "__main__":
    main()
