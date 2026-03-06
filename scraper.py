"""
Scraper module - fetches job listings from each company.

Strategy (in priority order, all free):
  1. Greenhouse API  - reliable JSON, no auth needed
  2. Lever API       - reliable JSON, no auth needed
  3. Direct scrape   - best effort HTTP + BeautifulSoup
"""

import hashlib
import time
from datetime import datetime, timezone, timedelta
import requests
from bs4 import BeautifulSoup
from config import TARGET_KEYWORDS, EXCLUDE_TITLE_KEYWORDS, RECENCY_HOURS

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}
REQUEST_TIMEOUT = 15


def _cutoff_time() -> datetime:
    """Jobs older than RECENCY_HOURS are ignored."""
    return datetime.now(timezone.utc) - timedelta(hours=RECENCY_HOURS)


def _parse_gh_timestamp(ts: str) -> datetime | None:
    """Parse Greenhouse ISO timestamp → UTC datetime."""
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return None


def _is_recent(posted_at: datetime | None) -> bool:
    """Return True if posted_at is within RECENCY_HOURS (or unknown)."""
    if posted_at is None:
        return True  # no timestamp → include it, can't tell
    return posted_at >= _cutoff_time()


def _make_id(company: str, title: str, url: str) -> str:
    """Stable unique ID for a job based on company + title + url."""
    raw = f"{company.lower()}|{title.lower()}|{url}"
    return hashlib.md5(raw.encode()).hexdigest()


def _matches_keywords(title: str) -> bool:
    """Return True if title matches target keywords and isn't an excluded senior role."""
    title_lower = title.lower()
    if any(ex in title_lower for ex in EXCLUDE_TITLE_KEYWORDS):
        return False
    return any(kw in title_lower for kw in TARGET_KEYWORDS)


def _is_usa(location: str) -> bool:
    """Loose check: is this job in the USA?"""
    if not location:
        return True  # unknown location - include it
    loc = location.lower()

    # Reject non-US locations FIRST (before city heuristics to avoid false positives)
    reject = [
        "canada", "ontario", "toronto", "vancouver", "montreal", "calgary",
        "india", "united kingdom", "london", "germany", "france",
        "australia", "singapore", "ireland", "netherlands", "poland",
        "ukraine", "brazil", "mexico", "colombia", "bengaluru", "hyderabad",
        "pune", "mumbai", "chennai", "delhi", "bangalore", "noida",
        "gurgaon", "amsterdam", "berlin", "paris",
        "sydney", "melbourne", "dublin", "warsaw", "kyiv", "remote - india",
        "remote india", "japan", "south korea", "china", "hong kong",
        "philippines", "argentina", "chile", "peru", "portugal", "spain",
        "italy", "sweden", "norway", "denmark", "finland", "switzerland",
        "serbia", "belgrade", "romania", "bucharest", "czech", "prague",
        "hungary", "budapest", "bulgaria", "sofia", "croatia", "zagreb",
        "slovakia", "turkey", "istanbul", "israel", "tel aviv", "egypt",
        "saudi arabia", "uae", "dubai", "kenya", "nigeria", "south africa",
        "new zealand", "auckland", "jakarta", "indonesia", "thailand",
        "vietnam", "malaysia", "kuala lumpur", "taiwan", "russia", "moscow",
        "zürich", "zurich",
    ]
    if any(r in loc for r in reject):
        return False

    # Strong accept signals - explicitly US
    accept = ["united states", ", us", "(us)", "usa", "u.s.", "remote - us",
              "remote us", "us remote", "us only"]
    if any(a in loc for a in accept):
        return True

    # US city/state signals
    us_places = [
        "san francisco", "new york", "seattle", "austin", "chicago",
        "boston", "denver", "los angeles", "atlanta", "dallas", "miami",
        "washington dc", "washington, dc", "portland", "phoenix", "raleigh",
        "minneapolis", "salt lake", "san jose", "san diego", "nashville",
        "bellevue", "mountain view", "menlo park", "palo alto",
        " ca,", " ny,", " wa,", " tx,", " il,", " ma,", " co,", " ga,",
        " nc,", " va,", " fl,", " or,", " az,",
        ", ny", ", wa", ", tx", ", il", ", ma", ", co", ", ga", ", nc",
        ", va", ", fl", ", ca ", "california", "new york city",
    ]
    if any(p in loc for p in us_places):
        return True

    # Plain "remote" with no country context - include it
    if "remote" in loc:
        return True

    return True


# ─────────────────────────────────────────────
# GREENHOUSE
# ─────────────────────────────────────────────
def scrape_greenhouse(company: dict) -> list[dict]:
    """
    Fetch jobs from Greenhouse's public API.
    Docs: https://developers.greenhouse.io/job-board.html
    """
    board_id = company["id"]
    url = f"https://boards-api.greenhouse.io/v1/boards/{board_id}/jobs"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            print(f"  [greenhouse] {company['name']}: HTTP {resp.status_code} - skipping")
            return []
        data = resp.json()
        jobs_raw = data.get("jobs", [])
    except Exception as e:
        print(f"  [greenhouse] {company['name']}: error - {e}")
        return []

    jobs = []
    skipped_old = 0
    for j in jobs_raw:
        title = j.get("title", "")
        location = j.get("location", {}).get("name", "")

        if not _matches_keywords(title):
            continue
        if not _is_usa(location):
            continue

        # Recency filter - skip jobs older than RECENCY_HOURS
        posted_at = _parse_gh_timestamp(j.get("updated_at"))
        if not _is_recent(posted_at):
            skipped_old += 1
            continue

        job_url = j.get("absolute_url", "")
        description = ""
        content = j.get("content", "")
        if content:
            soup = BeautifulSoup(content, "lxml")
            description = soup.get_text(separator=" ", strip=True)[:500]

        jobs.append({
            "id":          _make_id(company["name"], title, job_url),
            "company":     company["name"],
            "title":       title,
            "location":    location,
            "url":         job_url,
            "description": description,
            "posted_at":   posted_at.isoformat() if posted_at else None,
        })

    age_note = f", {skipped_old} older than {RECENCY_HOURS}h skipped" if skipped_old else ""
    print(f"  [greenhouse] {company['name']}: {len(jobs)} fresh matching jobs{age_note}")
    return jobs


# ─────────────────────────────────────────────
# LEVER
# ─────────────────────────────────────────────
def scrape_lever(company: dict) -> list[dict]:
    """
    Fetch jobs from Lever's public API.
    Returns JSON array of postings directly.
    """
    lever_id = company["id"]
    url = f"https://api.lever.co/v0/postings/{lever_id}?mode=json"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            print(f"  [lever] {company['name']}: HTTP {resp.status_code} - skipping")
            return []
        postings = resp.json()
        if not isinstance(postings, list):
            print(f"  [lever] {company['name']}: unexpected response format")
            return []
    except Exception as e:
        print(f"  [lever] {company['name']}: error - {e}")
        return []

    jobs = []
    skipped_old = 0
    for p in postings:
        title = p.get("text", "")
        location = p.get("categories", {}).get("location", "")
        commitment = p.get("categories", {}).get("commitment", "")

        if not _matches_keywords(title):
            continue
        if not _is_usa(location):
            continue

        # Recency filter - Lever uses Unix ms timestamps
        created_ms = p.get("createdAt")
        posted_at = None
        if created_ms:
            posted_at = datetime.fromtimestamp(created_ms / 1000, tz=timezone.utc)
        if not _is_recent(posted_at):
            skipped_old += 1
            continue

        job_url = p.get("hostedUrl", "")
        description_parts = []
        for section in p.get("lists", []):
            description_parts.append(section.get("text", ""))
            for item in section.get("content", "").split("<li>"):
                clean = BeautifulSoup(item, "lxml").get_text(strip=True)
                if clean:
                    description_parts.append(clean)
        description = " ".join(description_parts)[:500]

        jobs.append({
            "id":          _make_id(company["name"], title, job_url),
            "company":     company["name"],
            "title":       title,
            "location":    f"{location} {commitment}".strip(),
            "url":         job_url,
            "description": description,
            "posted_at":   posted_at.isoformat() if posted_at else None,
        })

    age_note = f", {skipped_old} older than {RECENCY_HOURS}h skipped" if skipped_old else ""
    print(f"  [lever] {company['name']}: {len(jobs)} fresh matching jobs{age_note}")
    return jobs


# ─────────────────────────────────────────────
# DIRECT SCRAPE (best effort)
# ─────────────────────────────────────────────
def scrape_generic(company: dict) -> list[dict]:
    """
    Generic HTTP scrape - looks for common job listing patterns.
    Works for static pages; JS-rendered pages will return 0 results.
    """
    url = company.get("url") or company.get("career_page", "")
    if not url:
        return []

    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            print(f"  [scrape] {company['name']}: HTTP {resp.status_code} - skipping")
            return []
        soup = BeautifulSoup(resp.text, "lxml")
    except Exception as e:
        print(f"  [scrape] {company['name']}: error - {e}")
        return []

    jobs = []
    seen_titles = set()

    # Look for anchor tags whose text matches our keywords
    # This is a heuristic - works for many simple career pages
    for tag in soup.find_all(["a", "h2", "h3", "h4", "li", "span", "div"]):
        text = tag.get_text(strip=True)
        if not text or len(text) > 120 or len(text) < 5:
            continue
        if not _matches_keywords(text):
            continue
        if text in seen_titles:
            continue

        # Try to get a link
        href = ""
        if tag.name == "a":
            href = tag.get("href", "")
        else:
            parent_a = tag.find_parent("a")
            if parent_a:
                href = parent_a.get("href", "")

        # Make absolute URL
        if href and href.startswith("/"):
            from urllib.parse import urlparse
            parsed = urlparse(url)
            href = f"{parsed.scheme}://{parsed.netloc}{href}"
        elif href and not href.startswith("http"):
            href = url.rstrip("/") + "/" + href.lstrip("/")

        job_url = href or company.get("career_page", url)
        seen_titles.add(text)
        jobs.append({
            "id":          _make_id(company["name"], text, job_url),
            "company":     company["name"],
            "title":       text,
            "location":    "USA",  # unknown for scraped pages
            "url":         job_url,
            "description": "",
        })

    print(f"  [scrape] {company['name']}: {len(jobs)} possible matches (heuristic)")
    return jobs


# ─────────────────────────────────────────────
# SMARTRECRUITERS
# ─────────────────────────────────────────────
def scrape_smartrecruiters(company: dict) -> list[dict]:
    """
    Fetch jobs from SmartRecruiters' public API.
    Free, no auth needed.
    API: https://api.smartrecruiters.com/v1/companies/{id}/postings
    """
    sr_id = company["id"]
    url = f"https://api.smartrecruiters.com/v1/companies/{sr_id}/postings"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT,
                            params={"limit": 100})
        if resp.status_code != 200:
            print(f"  [smartrecruit] {company['name']}: HTTP {resp.status_code} - skipping")
            return []
        data = resp.json()
        postings = data.get("content", [])
    except Exception as e:
        print(f"  [smartrecruit] {company['name']}: error - {e}")
        return []

    jobs = []
    skipped_old = 0
    for p in postings:
        title = p.get("name", "")
        loc = p.get("location", {})
        country = loc.get("country", "")
        city = loc.get("city", "")
        remote = loc.get("remote", False)
        location = f"{city}, {country}".strip(", ") if city or country else ("Remote" if remote else "")

        if not _matches_keywords(title):
            continue
        # SmartRecruiters country code: "US" = United States
        if country and country.upper() not in ("US", "USA", ""):
            if not remote:
                continue

        # Recency filter - SmartRecruiters uses releasedDate (ISO)
        posted_at = _parse_gh_timestamp(p.get("releasedDate"))
        if not _is_recent(posted_at):
            skipped_old += 1
            continue

        job_url = p.get("ref", "")
        jobs.append({
            "id":          _make_id(company["name"], title, job_url),
            "company":     company["name"],
            "title":       title,
            "location":    location,
            "url":         job_url,
            "description": "",
            "posted_at":   posted_at.isoformat() if posted_at else None,
        })

    age_note = f", {skipped_old} older than {RECENCY_HOURS}h skipped" if skipped_old else ""
    print(f"  [smartrecruit] {company['name']}: {len(jobs)} fresh matching jobs{age_note}")
    return jobs


# ─────────────────────────────────────────────
# MAIN ENTRY POINT
# ─────────────────────────────────────────────
def fetch_jobs(company: dict) -> list[dict]:
    """Dispatch to the right scraper based on company type."""
    ctype = company.get("type", "scrape")
    if ctype == "greenhouse":
        return scrape_greenhouse(company)
    elif ctype == "lever":
        return scrape_lever(company)
    elif ctype == "smartrecruiters":
        return scrape_smartrecruiters(company)
    else:
        return scrape_generic(company)


def fetch_all_jobs(companies: list[dict], seen_ids: set) -> list[dict]:
    """
    Fetch jobs from all companies, return only NEW jobs not in seen_ids.
    Adds a small delay between requests to be polite.
    """
    all_new_jobs = []

    for company in companies:
        try:
            jobs = fetch_jobs(company)
            new_jobs = [j for j in jobs if j["id"] not in seen_ids]
            all_new_jobs.extend(new_jobs)
        except Exception as e:
            print(f"  ERROR fetching {company['name']}: {e}")
        time.sleep(0.5)  # be polite to servers

    return all_new_jobs
