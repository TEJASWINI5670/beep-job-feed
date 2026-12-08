# Beep Engineering Assessment — Backend Track

**Repository:** https://github.com/TEJASWINI5670/beep-job-feed  
**Live API:** https://beep-job-feed-ig9s.onrender.com/jobs

## 1. What I changed

- `jobfeed/feed.py`: normalized city aliases and capitalization; parsed experience ranges using the smallest number (`0-2 yrs` → `0`); made duplicate detection case-insensitive and based on normalized company/title/city plus canonical URLs with tracking parameters removed.
- `jobfeed/feed.py`: added `search()` with optional city, title keyword (`role_contains`) and fresher-only filtering; results are sorted newest first.
- `jobfeed/api.py`: added a standard-library HTTP `GET /jobs` endpoint. It accepts `city`, `q` and `fresher_only` query parameters and returns JSON with `count` and `jobs`.
- `Procfile`: provides the command used to start the API on the hosting service.

## 2. Why

The fixes make city matching consistent, correctly interpret experience ranges, prevent duplicate posts from appearing, and ensure a non-fresher duplicate cannot hide a fresher-eligible post. The API makes the filtered feed available over HTTP without adding a web-framework dependency.

## 3. Tests

Ran `py -3.15 -m pytest -q` locally: **7 passed**.

## 4. API verification

- `GET /jobs` returned **176 jobs**.
- `GET /jobs?city=Pune&q=analyst` returned **1 result**: job `J156`, Data Analyst at Acme Labs, Pune, experience `0-2 yrs`.
- The API returned JSON with `count` and `jobs` fields.

## 5. Deployment

Deployed the backend to Render (Free instance). The service is marked Live:

https://beep-job-feed-ig9s.onrender.com

API endpoint: https://beep-job-feed-ig9s.onrender.com/jobs

## 6. Limitations / unfinished items

- Render's logs showed an HTTP `HEAD` request receiving `501 Unsupported method`. The tested `GET /jobs` requests worked; `HEAD` handling has not been implemented or verified.
- Render's free instance can spin down after inactivity, so the first request after idle time may be delayed.
- I chose the backend track and did not build a frontend.

## 7. AI-use disclosure

I used ChatGPT for debugging explanations, implementation guidance, code review, test-running guidance, and deployment instructions. I ran the test command locally, checked the API responses in the browser, and completed the GitHub and Render deployment steps.
