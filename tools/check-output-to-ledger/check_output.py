#!/usr/bin/env python3
"""Convert one website_status_check JSON output to one ledger JSONL line.

Usage:
  python3 check_output.py check.json

Reads exactly one file argument, never stdin, never the network,
and never writes any file. The input must be one JSON object of
the shape returned by a website_status_check tool call:
  {"ok": true, "tool": "website_status_check",
   "data": {"url": "https://example.com", "status_code": 200,
            "response_time_ms": 880, ...}, "meta": {...}}
Extra fields inside data (and at top level) are ignored. On
success it extracts url, status_code and response_time_ms from
data and prints exactly one ledger JSONL line to stdout:
  {"url": "https://example.com", "status_code": 200, "response_time_ms": 880}
Validation:
  - top level is a JSON object, ok is exactly true, data is an object.
  - url: string, http/https scheme, non-empty host, no whitespace,
    no credentials.
  - status_code: integer (not bool) from 100 to 599 inclusive.
  - response_time_ms: finite int/float (not bool), >= 0.
On any bad input (malformed JSON, missing fields, ok not true,
bad url/code/time, empty file, missing file, wrong argument
count) it prints the reason to stderr, prints nothing to
stdout, writes nothing, and exits 2. This tool never performs
a live HTTP check; live checks are done externally and their
JSON output is supplied as a file.
"""
import json
import math
import os
import sys
from urllib.parse import urlparse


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


def convert(obj):
    if not isinstance(obj, dict):
        raise ValueError("top level must be a JSON object")
    if obj.get("ok") is not True:
        raise ValueError("ok must be true")
    data = obj.get("data")
    if not isinstance(data, dict):
        raise ValueError("data must be a JSON object")
    for key in ("url", "status_code", "response_time_ms"):
        if key not in data:
            raise ValueError("data missing field: " + key)
    url = data["url"]
    if not _valid_url(url):
        raise ValueError("invalid http(s) url: %r" % (url,))
    code = data["status_code"]
    if isinstance(code, bool) or not isinstance(code, int):
        raise ValueError("status_code must be an integer: %r" % (code,))
    if not 100 <= code <= 599:
        raise ValueError("status_code out of range 100-599: %r" % (code,))
    rt = data["response_time_ms"]
    if isinstance(rt, bool) or not isinstance(rt, (int, float)):
        raise ValueError("response_time_ms must be a number: %r" % (rt,))
    if not math.isfinite(rt) or rt < 0:
        raise ValueError("response_time_ms must be finite and non-negative: %r" % (rt,))
    return {"url": url, "status_code": code, "response_time_ms": rt}


def convert_text(text):
    if not text.strip():
        raise ValueError("empty input")
    try:
        obj = json.loads(text)
    except Exception as exc:
        raise ValueError("invalid JSON: %s" % (exc,))
    return convert(obj)


def ledger_line(record):
    return json.dumps(record, separators=(", ", ": "))


def run_convert(text):
    return ledger_line(convert_text(text))


def main(argv):
    args = argv[1:]
    if len(args) != 1:
        print("usage: python3 check_output.py check.json", file=sys.stderr)
        return 2
    path = args[0]
    if not os.path.isfile(path):
        print("check_output: no such file: %r" % path, file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print("check_output: cannot read %r: %s" % (path, exc), file=sys.stderr)
        return 2
    try:
        line = run_convert(text)
    except ValueError as exc:
        print("check_output: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(line + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
