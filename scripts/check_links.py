#!/usr/bin/env python3
"""Check every entry link in README.md and learning-resources.md and write a dead-link report.

Exit code is always 0; when dead links are found they are written to the
--output file (default: dead-links.md). When everything is fine the output
file is removed so the workflow knows not to open an issue.
"""
import argparse
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

ENTRY_RE = re.compile(r"^\s*[-*+]\s+\[([^\]]+)\]\((https?://[^)\s]+)\)")
HEADING_RE = re.compile(r"^##\s+(.*)$")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def check(url):
    last = ""
    for _ in range(2):
        try:
            r = requests.get(url, headers=HEADERS, timeout=20, allow_redirects=True, stream=True)
            code = r.status_code
            r.close()
            if 200 <= code < 400:
                return {"status": code, "state": "ok"}
            if code in (401, 403, 429, 999):
                return {"status": code, "state": "blocked"}
            return {"status": code, "state": "dead"}
        except Exception as exc:
            last = type(exc).__name__
    return {"status": 0, "state": "dead", "error": last}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="dead-links.md")
    ap.add_argument("--workers", type=int, default=24)
    args = ap.parse_args()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    entries, seen = [], set()
    for fname in ("README.md", "learning-resources.md"):
        lines = open(os.path.join(root, fname), encoding="utf-8").read().splitlines()
        category = ""
        for line in lines:
            h = HEADING_RE.match(line)
            if h:
                category = fname + " / " + h.group(1).strip()
                continue
            m = ENTRY_RE.match(line)
            if not m:
                continue
            url = m.group(2).strip()
            key = url.rstrip("/").lower()
            if key in seen:
                continue
            seen.add(key)
            entries.append({"name": m.group(1).strip(), "url": url, "category": category})
    results = {}
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(check, e["url"]): e["url"] for e in entries}
        for fut in as_completed(futs):
            results[futs[fut]] = fut.result()
    dead = [e for e in entries if results[e["url"]]["state"] == "dead"]
    blocked = [e for e in entries if results[e["url"]]["state"] == "blocked"]
    print("checked", len(entries), "links | dead:", len(dead), "| bot-blocked:", len(blocked))
    out = os.path.join(root, args.output)
    if not dead:
        if os.path.exists(out):
            os.remove(out)
        print("No dead links found.")
        return 0
    rows = ["## Dead or unreachable links", "", "| Category | Tool | URL | Result |", "| --- | --- | --- | --- |"]
    for e in sorted(dead, key=lambda x: (x["category"], x["name"].lower())):
        res = results[e["url"]]
        detail = ("HTTP " + str(res["status"])) if res["status"] else ("connection error" + (" (" + res["error"] + ")" if res.get("error") else ""))
        rows.append("| " + e["category"] + " | " + e["name"].replace("|", "/") + " | " + e["url"] + " | " + detail + " |")
    text = "Automated weekly link check: " + str(len(dead)) + " of " + str(len(entries)) + " links failed. Bot-protected links (401/403/429) are not listed.\n\n" + "\n".join(rows) + "\n"
    open(out, "w", encoding="utf-8", newline="\n").write(text)
    print("report written to", args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
