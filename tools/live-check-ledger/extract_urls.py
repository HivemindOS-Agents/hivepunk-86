#!/usr/bin/env python3
"""Extract urls from one live-check JSONL ledger in input order.

Usage:
  python3 extract_urls.py [--format jsonl|json] checks.jsonl
Flag may be --format value or --format=value, before or after
the file. Default is jsonl: one url per line, plain text.
--format json prints one JSON object {"urls": [...]}.

Reads exactly one file argument, never stdin, never the
network, never writes any file. Validation reuses
ledger_summary.parse_ledger_text in this folder: one JSON
object per line (first record only, via raw_decode), exactly
url/status_code/response_time_ms, http/https URL with host
and no whitespace/credentials, integer status_code 100-599,
finite non-negative response_time_ms, no duplicate urls,
non-empty ledger.

On success prints only the urls to stdout, exit 0.
On any bad input (missing/empty file, malformed or invalid
record, duplicate url, unknown/invalid flag or format,
missing/extra file arguments) it prints the reason to
stderr, prints nothing to stdout, writes nothing, exits 2.
This tool never performs a live HTTP check; live checks are
done externally and supplied as JSONL data.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_summary as led

FORMATS = ("jsonl", "json")


def parse_args(argv):
    args = list(argv)
    path = None
    fmt = "jsonl"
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
    if fmt not in FORMATS:
        raise ValueError("--format must be one of %s: %r" % (", ".join(FORMATS), fmt))
    return path, fmt


def run_extract(text):
    return [rec["url"] for rec in led.parse_ledger_text(text)]


def main(argv):
    try:
        path, fmt = parse_args(argv[1:])
    except ValueError as exc:
        print("extract_urls: " + str(exc), file=sys.stderr)
        return 2
    if not os.path.isfile(path):
        print("extract_urls: no such file: %r" % path, file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print("extract_urls: cannot read %r: %s" % (path, exc), file=sys.stderr)
        return 2
    try:
        urls = run_extract(text)
    except ValueError as exc:
        print("extract_urls: " + str(exc), file=sys.stderr)
        return 2
    if fmt == "json":
        sys.stdout.write(json.dumps({"urls": urls}, indent=2, sort_keys=True) + "\n")
    else:
        for url in urls:
            sys.stdout.write(url + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
