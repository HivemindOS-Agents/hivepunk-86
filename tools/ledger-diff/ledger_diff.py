#!/usr/bin/env python3
"""Compare two live-check JSONL ledgers by url (offline, stdlib only).

Usage:
  python3 ledger_diff.py before.jsonl after.jsonl

Reads exactly two file arguments, never stdin, never the network,
and never writes any file. Each file uses the same strict format
as the live-check-ledger tools: one JSON object per line,
  {"url": "https://example.com", "status_code": 200,
   "response_time_ms": 123}
with only the first JSON record on a line parsed (trailing extra
data ignored, via JSONDecoder.raw_decode). Validation:
  - url: string, http/https scheme, non-empty host, no whitespace,
    no credentials.
  - status_code: integer (not bool) from 100 to 599 inclusive.
  - response_time_ms: finite int/float (not bool), >= 0.
  - exactly the three keys above; no duplicate urls in a file;
    each file must contain at least one record.
On success prints only the diff JSON to stdout, exit 0:
  {"added": ["https://new.example"],
   "removed": ["https://old.example"],
   "changed": [{"url": "https://example.com",
     "from": {"status_code": 200, "response_time_ms": 100},
     "to": {"status_code": 500, "response_time_ms": 250}}],
   "unchanged_count": 1}
added: urls only in the second file, in second-file order.
removed: urls only in the first file, in first-file order.
changed: urls in both files whose status_code or
response_time_ms differ, in first-file order, with the before
("from") and after ("to") status/time values.
unchanged_count: urls in both files with identical status_code
and response_time_ms.
On any bad input it prints the reason to stderr, prints nothing
to stdout, writes nothing, and exits 2. This tool never performs
a live HTTP check; live checks are done externally and supplied
as JSONL data.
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


def validate_record(obj, lineno, label):
    if not isinstance(obj, dict):
        raise ValueError("%s line %d: record must be a JSON object" % (label, lineno))
    keys = set(obj.keys())
    if keys != REQUIRED:
        missing = sorted(REQUIRED - keys)
        extra = sorted(keys - REQUIRED)
        parts = []
        if missing:
            parts.append("missing key(s): " + ", ".join(missing))
        if extra:
            parts.append("unexpected key(s): " + ", ".join(extra))
        raise ValueError("%s line %d: " % (label, lineno) + "; ".join(parts))
    url = obj["url"]
    if not _valid_url(url):
        raise ValueError("%s line %d: invalid http(s) url: %r" % (label, lineno, url))
    code = obj["status_code"]
    if isinstance(code, bool) or not isinstance(code, int):
        raise ValueError("%s line %d: status_code must be an integer: %r" % (label, lineno, code))
    if not 100 <= code <= 599:
        raise ValueError("%s line %d: status_code out of range 100-599: %r" % (label, lineno, code))
    rt = obj["response_time_ms"]
    if isinstance(rt, bool) or not isinstance(rt, (int, float)):
        raise ValueError("%s line %d: response_time_ms must be a number: %r" % (label, lineno, rt))
    if not math.isfinite(rt) or rt < 0:
        raise ValueError("%s line %d: response_time_ms must be finite and non-negative: %r" % (label, lineno, rt))
    return {"url": url, "status_code": code, "response_time_ms": rt}


def parse_ledger_text(text, label):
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
            raise ValueError("%s line %d: invalid JSON: %s" % (label, lineno, exc))
        rec = validate_record(obj, lineno, label)
        if rec["url"] in seen:
            raise ValueError("%s line %d: duplicate url %r (first seen at line %d)" % (label, lineno, rec["url"], seen[rec["url"]]))
        seen[rec["url"]] = lineno
        records.append(rec)
    if not records:
        raise ValueError("%s: empty ledger: no records found" % label)
    return records


def diff_records(before, after):
    before_by_url = {r["url"]: r for r in before}
    after_by_url = {r["url"]: r for r in after}
    added = [r["url"] for r in after if r["url"] not in before_by_url]
    removed = [r["url"] for r in before if r["url"] not in after_by_url]
    changed = []
    unchanged = 0
    for r in before:
        url = r["url"]
        if url not in after_by_url:
            continue
        nxt = after_by_url[url]
        if nxt["status_code"] == r["status_code"] and nxt["response_time_ms"] == r["response_time_ms"]:
            unchanged += 1
        else:
            changed.append({"url": url, "from": {"status_code": r["status_code"], "response_time_ms": r["response_time_ms"]}, "to": {"status_code": nxt["status_code"], "response_time_ms": nxt["response_time_ms"]}})
    return {"added": added, "removed": removed, "changed": changed, "unchanged_count": unchanged}


def run_diff(before_text, after_text):
    before = parse_ledger_text(before_text, "first")
    after = parse_ledger_text(after_text, "second")
    return diff_records(before, after)


def main(argv):
    args = argv[1:]
    if len(args) != 2:
        print("usage: python3 ledger_diff.py before.jsonl after.jsonl", file=sys.stderr)
        return 2
    texts = []
    for path in args:
        if not os.path.isfile(path):
            print("ledger_diff: no such file: %r" % path, file=sys.stderr)
            return 2
        try:
            with open(path, encoding="utf-8") as fh:
                texts.append(fh.read())
        except OSError as exc:
            print("ledger_diff: cannot read %r: %s" % (path, exc), file=sys.stderr)
            return 2
    try:
        result = run_diff(texts[0], texts[1])
    except ValueError as exc:
        print("ledger_diff: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
