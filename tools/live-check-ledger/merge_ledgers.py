#!/usr/bin/env python3
"""Merge two or more live-check JSONL ledgers and summarise them.

Usage:
  python3 merge_ledgers.py checks-1.jsonl checks-2.jsonl [more.jsonl ...]

Extension of ledger_summary.py in this folder: reads two or more
file arguments (never stdin, never the network, never writes),
validates every file with the same strict rules as
ledger_summary.parse_ledger_text, then combines the records in
argument order. A url that appears in more than one file (or
twice in one file) is rejected. Each input file must contain at
least one valid record.

On success prints only the merged summary JSON to stdout, exit 0,
with the same shape as ledger_summary.py:
  {"count": N, "ok_count": K, "by_status": {"200": K, ...},
   "mean_response_time_ms": X, "max_response_time_ms": Y,
   "urls": ["...", ...]}
On any bad input (fewer than two file arguments, missing or empty
file, malformed JSON, bad record, duplicate url across files)
it prints the reason to stderr, prints nothing to stdout, writes
nothing, and exits 2. This tool never performs a live HTTP check;
live checks are done externally and supplied as JSONL data.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_summary as led


def merge_records(texts):
    records = []
    seen = {}
    for idx, text in enumerate(texts, 1):
        try:
            part = led.parse_ledger_text(text)
        except ValueError as exc:
            raise ValueError("file %d: %s" % (idx, exc))
        for rec in part:
            if rec["url"] in seen:
                raise ValueError("duplicate url %r across files (file %d and file %d)" % (rec["url"], seen[rec["url"]], idx))
            seen[rec["url"]] = idx
            records.append(rec)
    if not records:
        raise ValueError("empty merged ledger: no records found")
    return records


def run_merge(texts, *more):
    # Accept either run_merge(texts) (main) or run_merge(text1, text2, ...)
    # as called by self_test.py. Merge validation/order unchanged.
    if isinstance(texts, str):
        texts = (texts,) + more
    elif more:
        texts = tuple(texts) + more
    return led.summarize(merge_records(texts))


def main(argv):
    args = argv[1:]
    if len(args) < 2:
        print("usage: python3 merge_ledgers.py checks-1.jsonl checks-2.jsonl [more.jsonl ...]", file=sys.stderr)
        return 2
    texts = []
    for path in args:
        if not os.path.isfile(path):
            print("merge_ledgers: no such file: %r" % path, file=sys.stderr)
            return 2
        try:
            with open(path, encoding="utf-8") as fh:
                texts.append(fh.read())
        except OSError as exc:
            print("merge_ledgers: cannot read %r: %s" % (path, exc), file=sys.stderr)
            return 2
    try:
        summary = run_merge(texts)
    except ValueError as exc:
        print("merge_ledgers: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
