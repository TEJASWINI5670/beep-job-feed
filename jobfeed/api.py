"""Minimal standard-library HTTP API for the job feed.

Run from the project root:
    python -m jobfeed.api

Then visit:
    http://127.0.0.1:8000/jobs?city=Pune&q=analyst
"""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


class JobFeedHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/jobs":
            self._send_json(404, {"error": "Not found. Try GET /jobs"})
            return

        params = parse_qs(parsed.query)
        city = params.get("city", [None])[0]
        role_contains = params.get("q", [None])[0]
        fresher_value = params.get("fresher_only", ["true"])[0].casefold()
        fresher_only = fresher_value not in {"false", "0", "no"}

        try:
            jobs = load(DATA_FILE)
            results = search(
                jobs,
                city=city,
                role_contains=role_contains,
                fresher_only=fresher_only,
            )
            self._send_json(200, {"count": len(results), "jobs": results})
        except (OSError, json.JSONDecodeError) as error:
            self._send_json(500, {"error": f"Could not load job data: {error}"})

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format_string, *args):
        # Keep the terminal output concise while developing.
        super().log_message(format_string, *args)


def main():
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))
    server = HTTPServer((host, port), JobFeedHandler)
    print(f"Job Feed API listening on {host}:{port}")
    print(f"Example: http://127.0.0.1:{port}/jobs?city=Pune&q=analyst")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Job Feed API...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
