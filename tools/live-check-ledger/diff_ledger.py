#!/usr/bin/env python3
"""Compare two live-check JSONL ledgers by url and print a diff.

Usage:
  python3 diff_ledger.py before.jsonl after.jsonl

Standalone differ in this folder. Reads exactly two file
arguments, never stdin, never the network, never writes any
file. Both files are parsed with ledger_summary.parse_ledger_text
in this folder (first JSON record only, via raw_decode): one
JSON object with exactly url, status_code, response_time_ms;
http/https URL with host and no whitespace/credentials; integer
status_code 100-599; finite non-negative response_time_ms;
no duplicate urls; neither file empty.

On success prints only the diff JSON to stdout, exit 0:
  {"added": [urls only in after, after-file order],
   "removed": [urls only in before, before-file order],
   "changed": [{"url": u, "from": {"status_code": A,
     "response_time_ms": B}, "to": {"status_code": C,
     "response_time_ms": D}} for urls in both whose
     status_code or response_time_ms differ, before-file order],
   "unchanged_count": count of urls in both with identical
     status_code and response_time_ms}

On any bad input (usage error, missing/unreadable file, malformed
or invalid record, duplicate url, empty file) it prints the
reason to stderr, prints nothing to stdout, writes nothing,
and exits 2. This tool never performs a live HTTP check; live
checks are done externally and supplied as JSONL.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_summary as led


def parse_args(argv):
    args = list(argv)
    if len(args) != 2:
        raise ValueError("expected exactly two file arguments")
    for arg in args:
        if arg.startswith("-"):
            raise ValueError("unknown argument: %r" % arg)
    return args[0], args[1]


def run_diff(before_text, after_text):
    before = led.parse_ledger_text(before_text)
    after = led.parse_ledger_text(after_text)
    before_by_url = {rec["url"]: rec for rec in before}
    after_by_url = {rec["url"]: rec for rec in after}
    added = [rec["url"] for rec in after if rec["url"] not in before_by_url]
    removed = [rec["url"] for rec in before if rec["url"] not in after_by_url]
    changed = []
    unchanged_count = 0
    for rec in before:
        other = after_by_url.get(rec["url"])
        if other is None:
            continue
        if rec["status_code"] != other["status_code"] or rec["response_time_ms"] != other["response_time_ms"]:
            changed.append({
                "url": rec["url"],
                "from": {"status_code": rec["status_code"], "response_time_ms": rec["response_time_ms"]},
                "to": {"status_code": other["status_code"], "response_time_ms": other["response_time_ms"]},
            })
        else:
            unchanged_count += 1
    return {"added": added, "removed": removed, "changed": changed, "unchanged_count": unchanged_count}


def main(argv):
    try:
        before_path, after_path = parse_args(argv[1:])
    except ValueError as exc:
        print("diff_ledger: " + str(exc), file=sys.stderr)
        return 2
    texts = []
    for path in (before_path, after_path):
        if not os.path.isfile(path):
            print("diff_ledger: no such file: %r" % path, file=sys.stderr)
            return 2
        try:
            with open(path, encoding="utf-8") as fh:
                texts.append(fh.read())
        except OSError as exc:
            print("diff_ledger: cannot read %r: %s" % (path, exc), file=sys.stderr)
            return 2
    try:
        result = run_diff(texts[0], texts[1])
    except ValueError as exc:
        print("diff_ledger: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
