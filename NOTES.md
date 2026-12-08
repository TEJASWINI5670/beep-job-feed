What broke: city aliases were case-sensitive, experience ranges used the last number, duplicate detection was case-sensitive.
Also found: dedupe ran before the fresher filter, so a senior twin could hide a fresher post (10 lost), and aliased cities (Bangalore/Bengaluru) were not treated as duplicates.
Changed: city normalization, min_years (smallest number), dedupe (case-insensitive, normalized city, tracking params ignored); filter first, then dedupe.
Added search(jobs, city=None, role_contains=None, fresher_only=True), newest first, and a standard-library GET /jobs API (city, q, fresher_only).
The API reads HOST and PORT from the environment (Procfile included).
Supplied tests are unchanged; tests/test_extra.py adds my own.
Threw away: nothing major; I did not build a frontend (chose the backend track).
Not done: I have not verified the live deployment beyond running it locally.
Run tests: python -m pytest -q. Run API: python -m jobfeed.api
