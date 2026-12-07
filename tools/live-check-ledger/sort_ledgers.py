#!/usr/bin/env python3
"""Sort one live-check JSONL ledger and print records.

Usage:
  python3 sort_ledgers.py [--by url|status_code|response_time_ms]
                          [--reverse] [--format json|jsonl] checks.jsonl
Flags may use --by value or --by=value and --format value or
--format=value, may appear before or after the file, and may be
combined. --reverse is a bare flag (no value). --by defaults to
url, --format defaults to jsonl.

Default output is unchanged JSONL: one record per line.
--format json prints a single JSON object {"records": [...]}
containing the sorted records in order. --format jsonl prints
JSONL as the default. Any other format value is rejected.

Reads exactly one file argument, never stdin, never the network,
and never writes any file. Validation reuses
ledger_summary.parse_ledger_text in this folder: one JSON object
per line (first record only, via raw_decode), http/https URL
with host and no whitespace/credentials, integer status_code
100-599, finite non-negative response_time_ms, exactly those
three keys, no duplicate urls, non-empty ledger.

Sorting is stable (Python's sorted): records that compare equal
on the --by key keep their original input order, including when
--reverse is given. Keys: url sorts lexicographically by the
URL string, status_code numerically, response_time_ms
numerically.

On success prints only the sorted records to stdout, exit 0.
On any bad input (missing/empty file, malformed or invalid
record, duplicate url, unknown argument, invalid --by or
--format value, missing file argument, extra arguments) it
prints the reason to stderr, prints nothing to stdout, writes
nothing, and exits 2. This tool never performs a live HTTP
check; live checks are done externally and supplied as JSONL.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_summary as led

BY_VALUES = ("url", "status_code", "response_time_ms")
FORMAT_VALUES = ("json", "jsonl")


def parse_args(argv):
    args = list(argv)
    path = None
    by = "url"
    reverse = False
    fmt = "jsonl"
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--by":
            if i + 1 >= len(args):
                raise ValueError("--by requires a value")
            by = args[i + 1]
            i += 2
        elif arg.startswith("--by="):
            by = arg.partition("=")[2]
            i += 1
        elif arg == "--reverse":
            reverse = True
            i += 1
        elif arg == "--format":
            if i + 1 >= len(args):
                raise ValueError("--format requires a value")
            fmt = args[i + 1]
            i += 2
        elif arg.startswith("--format="):
            fmt = arg.partition("=")[2]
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
    if by not in BY_VALUES:
        raise ValueError("--by must be one of %s: %r" % (", ".join(BY_VALUES), by))
    if fmt not in FORMAT_VALUES:
        raise ValueError("--format must be one of %s: %r" % (", ".join(FORMAT_VALUES), fmt))
    return path, by, reverse, fmt


def sort_records(records, by="url", reverse=False):
    return sorted(records, key=lambda rec: rec[by], reverse=reverse)


def run_sort(text, by="url", reverse=False):
    if by not in BY_VALUES:
        raise ValueError("--by must be one of %s: %r" % (", ".join(BY_VALUES), by))
    records = led.parse_ledger_text(text)
    return sort_records(records, by, reverse)


def main(argv):
    try:
        path, by, reverse, fmt = parse_args(argv[1:])
    except ValueError as exc:
        print("sort_ledgers: " + str(exc), file=sys.stderr)
        return 2
    if not os.path.isfile(path):
        print("sort_ledgers: no such file: %r" % path, file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print("sort_ledgers: cannot read %r: %s" % (path, exc), file=sys.stderr)
        return 2
    try:
        ordered = run_sort(text, by, reverse)
    except ValueError as exc:
        print("sort_ledgers: " + str(exc), file=sys.stderr)
        return 2
    if fmt == "json":
        sys.stdout.write(json.dumps({"records": ordered}, indent=2, sort_keys=True) + "\n")
    else:
        for rec in ordered:
            sys.stdout.write(json.dumps(rec, separators=(", ", ": ")) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
