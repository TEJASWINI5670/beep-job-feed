"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    """Load job records from a JSON file."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Normalize city aliases and capitalization consistently."""
    if not city:
        return ""
    cleaned = " ".join(str(city).strip().split())
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Return the smallest number of years an experience range accepts.

    'Fresher' and 'Internship' are treated as zero. Examples:
    '0-2 yrs' -> 0, '1-3 years' -> 1, '5+ years' -> 5.
    """
    if not experience:
        return None
    e = str(experience).strip().casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min((int(number) for number in nums), default=None)


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def _canonical_url(url):
    """Remove common tracking query parameters before comparing URLs."""
    if not url:
        return ""
    parts = urlsplit(str(url).strip())
    tracking_prefixes = ("utm_",)
    tracking_names = {"fbclid", "gclid", "mc_cid", "mc_eid", "ref", "source"}
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.casefold().startswith(tracking_prefixes)
        and key.casefold() not in tracking_names
    ]
    # Normalize host casing and remove a trailing slash from non-root paths.
    netloc = parts.netloc.casefold()
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.casefold(), netloc, path, urlencode(query), ""))


def dedupe(jobs):
    """Remove duplicate posts using case-insensitive fields and canonical URLs."""
    seen_details = set()
    seen_urls = set()
    out = []

    for job in jobs:
        company = str(job.get("company", "")).strip().casefold()
        title = str(job.get("title", "")).strip().casefold()
        city = normalize_city(job.get("city", "")).casefold()
        detail_key = (company, title, city)
        canonical_url = _canonical_url(job.get("url", ""))

        # A matching company/title/city OR matching canonical URL identifies
        # a duplicate. This also handles links with tracking parameters.
        duplicate = detail_key in seen_details or (
            canonical_url and canonical_url in seen_urls
        )
        if duplicate:
            continue

        seen_details.add(detail_key)
        if canonical_url:
            seen_urls.add(canonical_url)
        out.append(job)

    return out


def fresher_feed(jobs):
    """Return deduplicated fresher jobs with normalized city names."""
    return [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe([j for j in jobs if is_fresher(j)])
    ]


def _posted_sort_key(job):
    """ISO date strings sort newest-first; missing dates sort last."""
    return str(job.get("posted_on") or "")


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Search jobs by city and title substring, newest posts first.

    Args:
        jobs: Iterable of job dictionaries.
        city: Optional city name; aliases and capitalization are normalized.
        role_contains: Optional case-insensitive substring of the job title.
        fresher_only: If True, include only posts accepting 0 or 1 years.

    Returns:
        A list of deduplicated job dictionaries sorted newest first.
    """
    results = []

    wanted_city = normalize_city(city).casefold() if city else None
    wanted_role = str(role_contains).strip().casefold() if role_contains else None

    for original in jobs:
        job = dict(original)
        job["city"] = normalize_city(job.get("city", ""))

        if fresher_only and not is_fresher(job):
            continue
        if wanted_city and job["city"].casefold() != wanted_city:
            continue
        if wanted_role and wanted_role not in str(job.get("title", "")).casefold():
            continue
        results.append(job)

    # Dedupe after filtering so a non-fresher twin cannot hide a fresher post.
    return sorted(dedupe(results), key=_posted_sort_key, reverse=True)
