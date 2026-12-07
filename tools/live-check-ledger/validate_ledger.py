#!/usr/bin/env python3
"""Validate each line of one live-check JSONL ledger and print a count summary.

Usage:
  python3 validate_ledger.py checks.jsonl

Standalone per-line validator in this folder. Reads exactly one
file argument, never stdin, never the network, never writes any
file. Each line is checked with ledger_summary.parse_ledger_text
in this folder (first JSON record only, via raw_decode): one
JSON object with exactly url, status_code, response_time_ms;
http/https URL with host and no whitespace/credentials; integer
status_code 100-599; finite non-negative response_time_ms.
Blank lines are invalid, and a url repeated on a later line is
invalid on that later line (duplicate url).

On a readable file it prints only the report JSON to stdout:
  {"file": path, "line_count": N, "valid_count": V,
   "invalid_count": I, "by_status": {"200": K, ...},
   "urls": [valid urls in input order],
   "errors": [{"line": L, "error": "..."}, ...]}
Exit 0 when every line is valid, exit 2 when any line is invalid
(including an empty file, reported as line 0). On usage errors
(missing/extra/flag arguments, missing or unreadable file) it
prints the reason to stderr, prints nothing to stdout, writes
nothing, and exits 2. This tool never performs a live HTTP
check; live checks are done externally and supplied as JSONL.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_summary as led


def parse_args(argv):
    args = list(argv)
    if len(args) != 1:
        raise ValueError("expected exactly one file argument")
    if args[0].startswith("-"):
        raise ValueError("unknown argument: %r" % args[0])
    return args[0]


def validate_text(text, path="-"):
    lines = text.splitlines()
    errors = []
    records = []
    seen = set()
    for lineno, line in enumerate(lines, 1):
        if line.strip() == "":
            errors.append({"line": lineno, "error": "empty line"})
            continue
        try:
            rec = led.parse_ledger_text(line)[0]
        except ValueError as exc:
            errors.append({"line": lineno, "error": str(exc)})
            continue
        if rec["url"] in seen:
            errors.append({"line": lineno, "error": "duplicate url %r" % rec["url"]})
            continue
        seen.add(rec["url"])
        records.append(rec)
    if not lines:
        errors.append({"line": 0, "error": "empty ledger: no lines found"})
    by_status = {}
    for rec in records:
        key = str(rec["status_code"])
        by_status[key] = by_status.get(key, 0) + 1
    by_status = {k: by_status[k] for k in sorted(by_status, key=int)}
    return {
        "file": path,
        "line_count": len(lines),
        "valid_count": len(records),
        "invalid_count": len(errors),
        "by_status": by_status,
        "urls": [rec["url"] for rec in records],
        "errors": errors,
    }


def run_validate(text, path="-"):
    return validate_text(text, path)


def main(argv):
    try:
        path = parse_args(argv[1:])
    except ValueError as exc:
        print("validate_ledger: " + str(exc), file=sys.stderr)
        return 2
    if not os.path.isfile(path):
        print("validate_ledger: no such file: %r" % path, file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print("validate_ledger: cannot read %r: %s" % (path, exc), file=sys.stderr)
        return 2
    report = validate_text(text, path)
    sys.stdout.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return 0 if report["invalid_count"] == 0 else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
