#!/usr/bin/env python3
"""Summarise a live-check JSONL ledger (offline, stdlib only).

Usage:
  python3 ledger_summary.py checks.jsonl

Reads exactly one file argument, never stdin, and never uses the
network. Each non-blank line must be one JSON object:
  {"url": "https://example.com", "status_code": 200,
   "response_time_ms": 123}
Parsing uses JSONDecoder.raw_decode, so only the first JSON record
on each line is parsed and any trailing extra data is ignored.
Validation:
  - url: string, http/https scheme, non-empty host, no whitespace,
    no credentials.
  - status_code: integer (not bool) from 100 to 599 inclusive.
  - response_time_ms: finite int/float (not bool), >= 0.
  - no extra or missing keys; no duplicate url values.
On success prints only the summary JSON to stdout, exit 0:
  {"count": N, "ok_count": K, "by_status": {"200": K, ...},
   "mean_response_time_ms": X, "max_response_time_ms": Y,
   "urls": ["...", ...]}
ok_count counts status_code 200-299. by_status maps the status
code as a string to its count. urls are in input order.
On any bad input (malformed JSON, bad record, duplicate url,
empty ledger, missing file, wrong argument count) it prints the
reason to stderr, prints nothing to stdout, writes nothing, and
exits 2. This tool never writes any file and never performs a
live HTTP check; live checks are done externally and their
results are supplied as JSONL data.
"""
import json
import math
import os
import sys
from urllib.parse import urlparse

REQUIRED = {"url", "status_code", "response_time_ms"}


def _valid_url(url):
    if not isinstance(url, str) or not url:
        return False
    if any(c.isspace() for c in url):
        return False
    try:
        parsed = urlparse(url)
    except Exception:
        return False
    if parsed.scheme not in ("http", "https"):
        return False
    if not parsed.hostname:
        return False
    if parsed.username or parsed.password:
        return False
    return True


def validate_record(obj, lineno):
    if not isinstance(obj, dict):
        raise ValueError("line %d: record must be a JSON object" % lineno)
    keys = set(obj.keys())
    if keys != REQUIRED:
        missing = sorted(REQUIRED - keys)
        extra = sorted(keys - REQUIRED)
        parts = []
        if missing:
            parts.append("missing key(s): " + ", ".join(missing))
        if extra:
            parts.append("unexpected key(s): " + ", ".join(extra))
        raise ValueError("line %d: " % lineno + "; ".join(parts))
    url = obj["url"]
    if not _valid_url(url):
        raise ValueError("line %d: invalid http(s) url: %r" % (lineno, url))
    code = obj["status_code"]
    if isinstance(code, bool) or not isinstance(code, int):
        raise ValueError("line %d: status_code must be an integer: %r" % (lineno, code))
    if not 100 <= code <= 599:
        raise ValueError("line %d: status_code out of range 100-599: %r" % (lineno, code))
    rt = obj["response_time_ms"]
    if isinstance(rt, bool) or not isinstance(rt, (int, float)):
        raise ValueError("line %d: response_time_ms must be a number: %r" % (lineno, rt))
    if not math.isfinite(rt) or rt < 0:
        raise ValueError("line %d: response_time_ms must be finite and non-negative: %r" % (lineno, rt))
    return {"url": url, "status_code": code, "response_time_ms": rt}


def parse_ledger_text(text):
    records = []
    seen = {}
    decoder = json.JSONDecoder()
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            obj, _end = decoder.raw_decode(stripped)
        except Exception as exc:
            raise ValueError("line %d: invalid JSON: %s" % (lineno, exc))
        rec = validate_record(obj, lineno)
        if rec["url"] in seen:
            raise ValueError("line %d: duplicate url %r (first seen at line %d)" % (lineno, rec["url"], seen[rec["url"]]))
        seen[rec["url"]] = lineno
        records.append(rec)
    if not records:
        raise ValueError("empty ledger: no records found")
    return records


def summarize(records):
    by_status = {}
    for rec in records:
        key = str(rec["status_code"])
        by_status[key] = by_status.get(key, 0) + 1
    times = [rec["response_time_ms"] for rec in records]
    return {
        "count": len(records),
        "ok_count": sum(1 for rec in records if 200 <= rec["status_code"] <= 299),
        "by_status": by_status,
        "mean_response_time_ms": sum(times) / len(times),
        "max_response_time_ms": max(times),
        "urls": [rec["url"] for rec in records],
    }


def run_ledger(text):
    return summarize(parse_ledger_text(text))


def main(argv):
    args = argv[1:]
    if len(args) != 1:
        print("usage: python3 ledger_summary.py checks.jsonl", file=sys.stderr)
        return 2
    path = args[0]
    if not os.path.isfile(path):
        print("ledger_summary: no such file: %r" % path, file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print("ledger_summary: cannot read %r: %s" % (path, exc), file=sys.stderr)
        return 2
    try:
        summary = run_ledger(text)
    except ValueError as exc:
        print("ledger_summary: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
