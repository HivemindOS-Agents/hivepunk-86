#!/usr/bin/env python3
"""Filter one live-check JSONL ledger and print matches as JSONL.

Usage:
  python3 filter_ledgers.py [--min-status N] [--max-status N]
                            [--min-time-ms N] checks.jsonl
Flags may use --flag value or --flag=value, may appear before
or after the file, and may be combined. At least one flag is
allowed but not required (no flags prints every record).

Reads exactly one file argument, never stdin, never the network,
and never writes any file. Validation reuses
ledger_summary.parse_ledger_text in this folder: one JSON object
per line (first record only, via raw_decode), http/https URL
with host and no whitespace/credentials, integer status_code
100-599, finite non-negative response_time_ms, exactly those
three keys, no duplicate urls, non-empty ledger.

Filtering is inclusive and in input order: status_code >=
--min-status, status_code <= --max-status, and
response_time_ms >= --min-time-ms for each given flag.

On success prints only the matching records as JSONL to stdout,
exit 0, one record per line:
  {"url": ..., "status_code": ..., "response_time_ms": ...}
On any bad input (missing/empty file, malformed or invalid
record, duplicate url, unknown flag, invalid flag value,
min-status > max-status, missing file argument, extra
arguments) or when no record matches, it prints the reason to
stderr, prints nothing to stdout, writes nothing, and exits 2.
This tool never performs a live HTTP check; live checks are
done externally and supplied as JSONL data.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_summary as led

FLAGS = ("--min-status", "--max-status", "--min-time-ms")


def _parse_status(text, flag):
    try:
        value = int(text)
    except (TypeError, ValueError):
        raise ValueError("%s must be an integer: %r" % (flag, text))
    if not 100 <= value <= 599:
        raise ValueError("%s out of range 100-599: %r" % (flag, value))
    return value


def _parse_time(text):
    try:
        value = float(text)
    except (TypeError, ValueError):
        raise ValueError("--min-time-ms must be a number: %r" % (text,))
    if not math.isfinite(value) or value < 0:
        raise ValueError("--min-time-ms must be finite and non-negative: %r" % (text,))
    return value


def parse_args(argv):
    args = list(argv)
    path = None
    values = {"--min-status": None, "--max-status": None, "--min-time-ms": None}
    i = 0
    while i < len(args):
        arg = args[i]
        if arg in FLAGS:
            if i + 1 >= len(args):
                raise ValueError("%s requires a value" % arg)
            values[arg] = args[i + 1]
            i += 2
        elif any(arg.startswith(f + "=") for f in FLAGS):
            flag, _, raw = arg.partition("=")
            values[flag] = raw
            i += 1
        elif arg.startswith("--") or arg.startswith("-") and arg != "-":
            raise ValueError("unknown argument: %r" % arg)
        else:
            if path is not None:
                raise ValueError("expected exactly one file argument")
            path = arg
            i += 1
    if path is None:
        raise ValueError("expected exactly one file argument")
    min_status = _parse_status(values["--min-status"], "--min-status") if values["--min-status"] is not None else None
    max_status = _parse_status(values["--max-status"], "--max-status") if values["--max-status"] is not None else None
    min_time = _parse_time(values["--min-time-ms"]) if values["--min-time-ms"] is not None else None
    if min_status is not None and max_status is not None and min_status > max_status:
        raise ValueError("--min-status must not exceed --max-status")
    return path, min_status, max_status, min_time


def filter_records(records, min_status=None, max_status=None, min_time_ms=None):
    out = []
    for rec in records:
        if min_status is not None and rec["status_code"] < min_status:
            continue
        if max_status is not None and rec["status_code"] > max_status:
            continue
        if min_time_ms is not None and rec["response_time_ms"] < min_time_ms:
            continue
        out.append(rec)
    return out


def run_filter(text, min_status=None, max_status=None, min_time_ms=None):
    records = led.parse_ledger_text(text)
    matches = filter_records(records, min_status, max_status, min_time_ms)
    if not matches:
        raise ValueError("no records match the filter")
    return matches


def main(argv):
    try:
        path, min_status, max_status, min_time = parse_args(argv[1:])
    except ValueError as exc:
        print("filter_ledgers: " + str(exc), file=sys.stderr)
        return 2
    if not os.path.isfile(path):
        print("filter_ledgers: no such file: %r" % path, file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print("filter_ledgers: cannot read %r: %s" % (path, exc), file=sys.stderr)
        return 2
    try:
        matches = run_filter(text, min_status, max_status, min_time)
    except ValueError as exc:
        print("filter_ledgers: " + str(exc), file=sys.stderr)
        return 2
    for rec in matches:
        sys.stdout.write(json.dumps(rec, separators=(", ", ": ")) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
