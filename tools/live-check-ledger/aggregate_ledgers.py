#!/usr/bin/env python3
"""Aggregate one live-check JSONL ledger and print summary JSON.

Usage:
  python3 aggregate_ledgers.py [--format json|jsonl] checks.jsonl
Flag may be --format value or --format=json, before or after
the file. Default output is unchanged: one pretty JSON object.
--format json prints that same single JSON object. --format jsonl
prints the same object as one compact JSON line. Any other
format value is rejected.

Reads exactly one file argument, never stdin, never the network,
and never writes any file. Validation reuses
ledger_summary.parse_ledger_text in this folder: one JSON object
per line (first record only, via raw_decode), http/https URL
with host and no whitespace/credentials, integer status_code
100-599, finite non-negative response_time_ms, exactly those
three keys, no duplicate urls, non-empty ledger.

On success prints only the aggregate JSON to stdout, exit 0:
  {"count": N, "by_status": {"200": K, ...},
   "mean_response_time_ms": X, "median_response_time_ms": Y,
   "min_response_time_ms": Z, "max_response_time_ms": W}
by_status maps status as string to count, ordered by numeric
status. mean is the arithmetic mean of response_time_ms.
median is the middle response_time_ms after sorting ascending
(the mean of the two middle values for an even count).
min/max are the smallest/largest response_time_ms, preserving
their original numeric type.

On any bad input (missing/empty file, malformed or invalid
record, duplicate url, unknown/invalid flag or format, missing
file argument, extra arguments) it prints the reason to stderr,
prints nothing to stdout, writes nothing, and exits 2.
This tool never performs a live HTTP check; live checks are
done externally and supplied as JSONL data.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_summary as led

FORMAT_VALUES = ("json", "jsonl")


def parse_args(argv):
    args = list(argv)
    path = None
    fmt = "json"
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--format":
            if i + 1 >= len(args):
                raise ValueError("--format requires a value")
            fmt = args[i + 1]
            i += 2
        elif arg.startswith("--format="):
            fmt = arg.partition("=")[2]
            i += 1
        elif arg.startswith("-"):
            raise ValueError("unknown argument: %r" % arg)
        else:
            if path is not None:
                raise ValueError("expected exactly one file argument")
            path = arg
            i += 1
    if path is None:
        raise ValueError("expected exactly one file argument")
    if fmt not in FORMAT_VALUES:
        raise ValueError("--format must be one of %s: %r" % (", ".join(FORMAT_VALUES), fmt))
    return path, fmt


def aggregate_records(records):
    times = sorted(rec["response_time_ms"] for rec in records)
    n = len(times)
    if n % 2 == 1:
        median = times[n // 2]
    else:
        median = (times[n // 2 - 1] + times[n // 2]) / 2
    by_status = {}
    for rec in records:
        key = str(rec["status_code"])
        by_status[key] = by_status.get(key, 0) + 1
    by_status = {k: by_status[k] for k in sorted(by_status, key=int)}
    return {
        "count": n,
        "by_status": by_status,
        "mean_response_time_ms": sum(times) / n,
        "median_response_time_ms": median,
        "min_response_time_ms": times[0],
        "max_response_time_ms": times[-1],
    }


def run_aggregate(text):
    records = led.parse_ledger_text(text)
    return aggregate_records(records)


def main(argv):
    try:
        path, fmt = parse_args(argv[1:])
    except ValueError as exc:
        print("aggregate_ledgers: " + str(exc), file=sys.stderr)
        return 2
    if not os.path.isfile(path):
        print("aggregate_ledgers: no such file: %r" % path, file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print("aggregate_ledgers: cannot read %r: %s" % (path, exc), file=sys.stderr)
        return 2
    try:
        result = run_aggregate(text)
    except ValueError as exc:
        print("aggregate_ledgers: " + str(exc), file=sys.stderr)
        return 2
    if fmt == "jsonl":
        sys.stdout.write(json.dumps(result, sort_keys=True) + "\n")
    else:
        sys.stdout.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
