#!/usr/bin/env python3
"""Probe a public URL and record whether it responds.

Usage:
  python3 space_probe.py [URL] [--timeout SECONDS] [--format jsonl|json] [--ledger FILE]
Default URL is the Space discussion asked for in opp-86-192:
  https://huggingface.co/spaces/kulkas2pintu/wan777/discussions/14
Default output is one JSONL record to stdout. --format json
prints the same record as one JSON object. --ledger FILE
appends the JSONL record to FILE (creating it if needed);
without --ledger nothing is written. Never reads stdin.

Record shape:
  {"url": str, "responds": bool, "status_code": int|null,
   "response_time_ms": int, "tls_present": bool,
   "final_url": str|null, "error": str|null}
responds is true when an HTTP response was received with a
status code in 100-599 (including 4xx/5xx, which are responses
with an error status; error stays null for those). A network
failure (DNS, connection, timeout) gives responds false,
status_code null and a short error string. tls_present is true
only for https URLs that returned a response or an HTTPError.

On usage errors (unknown flag, bad --format/--timeout, extra
positional argument, invalid URL) it prints the reason to
stderr, prints nothing to stdout, writes nothing, exits 2.
A probe that runs but gets no response exits 0 with a
responds=false record: the probe itself succeeded.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_URL = "https://huggingface.co/spaces/kulkas2pintu/wan777/discussions/14"
FORMATS = ("jsonl", "json")


def validate_url(url):
    if not isinstance(url, str) or not url:
        raise ValueError("url must be a non-empty string")
    if any(ch.isspace() for ch in url):
        raise ValueError("url must not contain whitespace")
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https"):
        raise ValueError("url scheme must be http or https")
    if not parts.hostname:
        raise ValueError("url must have a host")
    if parts.username or parts.password:
        raise ValueError("url must not contain credentials")
    return url


def build_record(url, status_code, response_time_ms, final_url=None, error=None):
    validate_url(url)
    if status_code is not None:
        if not isinstance(status_code, int) or isinstance(status_code, bool) or not 100 <= status_code <= 599:
            raise ValueError("status_code must be an integer in 100-599 or null")
    if not isinstance(response_time_ms, (int, float)) or isinstance(response_time_ms, bool) or response_time_ms < 0:
        raise ValueError("response_time_ms must be a finite non-negative number")
    responds = status_code is not None
    tls = urllib.parse.urlsplit(url).scheme == "https" and (
        responds or (error is None and status_code is not None))
    return {
        "url": url,
        "responds": responds,
        "status_code": status_code,
        "response_time_ms": int(round(response_time_ms)),
        "tls_present": tls,
        "final_url": final_url,
        "error": error,
    }


def probe_url(url, timeout=10, opener=None):
    validate_url(url)
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout must be a positive number")
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "space-probe/1.0"})
    start = time.monotonic()
    try:
        if opener is not None:
            resp = opener(req, timeout=timeout)
        else:
            resp = urllib.request.urlopen(req, timeout=timeout)
        with resp:
            status = getattr(resp, "status", None)
            if status is None and hasattr(resp, "getcode"):
                status = resp.getcode()
            final = resp.geturl() if hasattr(resp, "geturl") else url
        return build_record(url, status, (time.monotonic() - start) * 1000, final_url=final)
    except urllib.error.HTTPError as exc:
        return build_record(url, exc.code, (time.monotonic() - start) * 1000, final_url=getattr(exc, "url", url))
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        return build_record(url, None, (time.monotonic() - start) * 1000, final_url=None, error=str(exc)[:200] or exc.__class__.__name__)


def summarize(records):
    records = list(records)
    return {
        "count": len(records),
        "responds_count": sum(1 for r in records if r["responds"]),
        "urls": [r["url"] for r in records],
    }


def parse_args(argv):
    args = list(argv)
    url = DEFAULT_URL
    timeout = 10.0
    fmt = "jsonl"
    ledger = None
    seen_url = False
    i = 0
    while i < len(args):
        arg = args[i]
        if arg in ("--timeout", "--format", "--ledger"):
            if i + 1 >= len(args):
                raise ValueError(arg + " requires a value")
            val = args[i + 1]
            if arg == "--timeout":
                try:
                    timeout = float(val)
                except ValueError:
                    raise ValueError("--timeout must be a number")
                if timeout <= 0:
                    raise ValueError("--timeout must be positive")
            elif arg == "--format":
                fmt = val
            else:
                ledger = val
            i += 2
        elif arg.startswith("--timeout=") or arg.startswith("--format=") or arg.startswith("--ledger="):
            key, _, val = arg[2:].partition("=")
            if key == "timeout":
                try:
                    timeout = float(val)
                except ValueError:
                    raise ValueError("--timeout must be a number")
                if timeout <= 0:
                    raise ValueError("--timeout must be positive")
            elif key == "format":
                fmt = val
            else:
                ledger = val
            i += 1
        elif arg.startswith("-"):
            raise ValueError("unknown argument: %r" % arg)
        else:
            if seen_url:
                raise ValueError("expected at most one URL argument")
            url = arg
            seen_url = True
            i += 1
    if fmt not in FORMATS:
        raise ValueError("--format must be one of %s: %r" % (", ".join(FORMATS), fmt))
    validate_url(url)
    return url, timeout, fmt, ledger


def main(argv):
    try:
        url, timeout, fmt, ledger = parse_args(argv[1:])
    except ValueError as exc:
        print("space_probe: " + str(exc), file=sys.stderr)
        return 2
    record = probe_url(url, timeout=timeout)
    line = json.dumps(record, sort_keys=True)
    if ledger is not None:
        try:
            with open(ledger, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        except OSError as exc:
            print("space_probe: cannot write ledger %r: %s" % (ledger, exc), file=sys.stderr)
            return 2
    if fmt == "json":
        sys.stdout.write(json.dumps(record, indent=2, sort_keys=True) + "\n")
    else:
        sys.stdout.write(line + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
