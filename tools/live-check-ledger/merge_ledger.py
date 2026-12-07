#!/usr/bin/env python3
"""Merge 2+ live-check JSONL ledgers by url, keeping the last record.

Usage:
  python3 merge_ledger.py a.jsonl b.jsonl [c.jsonl ...]

Standalone merger in this folder. Reads two or more file
arguments, never stdin, never the network, never writes any
file. Each file is parsed separately with
ledger_summary.parse_ledger_text in this folder (first JSON
record only, via raw_decode): one JSON object with exactly
url, status_code, response_time_ms; http/https URL with host
and no whitespace/credentials; integer status_code 100-599;
finite non-negative response_time_ms; no duplicate urls
within a single file; no empty file. A url repeated across
files is the merge case, not an error: the last record for a
url (in file-argument order, then line order) wins. Result
order is first-appearance order of each url.

On success prints only the summary JSON to stdout, exit 0:
  {"count": N, "ok_count": count of status_code 200-299,
   "by_status": {"<code>": count, ...},
   "mean_response_time_ms": float, "max_response_time_ms": ...,
   "urls": [merged urls in first-appearance order]}
This is ledger_summary.summarize applied to the merged records.

On any bad input (usage error such as fewer than two files or
a flag-like argument, missing/unreadable file, malformed or
invalid record, duplicate url within one file, empty file) it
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
    if len(args) < 2:
        raise ValueError("expected at least two file arguments")
    for arg in args:
        if arg.startswith("-"):
            raise ValueError("unknown argument: %r" % arg)
    return args


def run_merge(texts):
    texts = list(texts)
    if len(texts) < 2:
        raise ValueError("expected at least two ledgers")
    by_url = {}
    for text in texts:
        for rec in led.parse_ledger_text(text):
            by_url[rec["url"]] = rec
    return led.summarize(list(by_url.values()))


def main(argv):
    try:
        paths = parse_args(argv[1:])
    except ValueError as exc:
        print("merge_ledger: " + str(exc), file=sys.stderr)
        return 2
    texts = []
    for path in paths:
        if not os.path.isfile(path):
            print("merge_ledger: no such file: %r" % path, file=sys.stderr)
            return 2
        try:
            with open(path, encoding="utf-8") as fh:
                texts.append(fh.read())
        except OSError as exc:
            print("merge_ledger: cannot read %r: %s" % (path, exc), file=sys.stderr)
            return 2
    try:
        result = run_merge(texts)
    except ValueError as exc:
        print("merge_ledger: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
