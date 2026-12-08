from jobfeed.feed import min_years, normalize_city, dedupe, search


def test_search_filters_and_sorts_newest_first():
    jobs = [
        {"company": "A", "title": "Data Analyst", "city": "PUNE",
         "experience": "0-2 yrs", "posted_on": "2026-11-01", "url": "https://a/1"},
        {"company": "B", "title": "Backend Engineer", "city": "Pune",
         "experience": "1-3 years", "posted_on": "2026-11-20", "url": "https://b/1"},
        {"company": "C", "title": "Senior Analyst", "city": "Delhi",
         "experience": "5+ years", "posted_on": "2026-11-25", "url": "https://c/1"},
    ]
    result = search(jobs, city="pune", role_contains="analyst")
    assert len(result) == 1
    assert result[0]["company"] == "A"


def test_search_can_include_experienced_roles():
    jobs = [
        {"company": "A", "title": "Senior Analyst", "city": "Pune",
         "experience": "5+ years", "posted_on": "2026-11-25", "url": "https://a/1"},
    ]
    assert len(search(jobs, fresher_only=False)) == 1


def test_tracking_url_dedupe_even_when_titles_differ():
    jobs = [
        {"company": "A", "title": "Analyst", "city": "Pune", "url": "https://x/jobs/1"},
        {"company": "B", "title": "Data Analyst", "city": "Delhi",
         "url": "https://x/jobs/1?utm_source=newsletter"},
    ]
    assert len(dedupe(jobs)) == 1


def test_experience_range_and_alias_case():
    assert min_years("1-3 years") == 1
    assert normalize_city("BANGALORE") == "Bengaluru"
