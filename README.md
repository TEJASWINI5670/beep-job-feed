# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `python -m pytest -q`. All 7 tests pass.


## Run the tests

```bash
python -m pip install pytest
python -m pytest -q
```

## Run the search API

No web framework is required; the API uses Python's standard library.

```bash
python -m jobfeed.api
```

Example requests:

- `http://127.0.0.1:8000/jobs`
- `http://127.0.0.1:8000/jobs?city=Pune&q=analyst`
- `http://127.0.0.1:8000/jobs?fresher_only=false`

The response is JSON with `count` and `jobs` fields. Results are sorted newest first.
