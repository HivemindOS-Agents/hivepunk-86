#!/usr/bin/env python3
"""Validate a --dry-run --json manifest {planned_files,count,urls}.

Usage:
  python3 manifest_check.py manifest.json

Reads exactly one file argument, never stdin. The file must contain a
JSON object with exactly the keys planned_files, count and urls:
  - planned_files: list of non-empty strings, no duplicates
  - urls: list of strings, each an http:// or https:// URL with a host,
    no whitespace and no credentials
  - count: an int equal to both len(planned_files) and len(urls)

On success prints an ok line and exits 0. On any bad input prints a
message to stderr, prints nothing to stdout, writes nothing, exits 2.
This tool never writes any file. No network access is used.
"""
import json
import os
import sys
from urllib.parse import urlparse


def _is_valid_http_url(url):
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


def validate_manifest(data):
    """Return list of error strings; empty means valid."""
    errors = []
    if not isinstance(data, dict):
        return ["manifest must be a JSON object"]
    expected = {"planned_files", "count", "urls"}
    keys = set(data.keys())
    if keys != expected:
        missing = sorted(expected - keys)
        extra = sorted(keys - expected)
        if missing:
            errors.append("missing key(s): " + ", ".join(missing))
        if extra:
            errors.append("unexpected key(s): " + ", ".join(extra))
        return errors
    planned = data["planned_files"]
    urls = data["urls"]
    count = data["count"]
    if not isinstance(planned, list):
        errors.append("planned_files must be a list")
        planned = []
    if not isinstance(urls, list):
        errors.append("urls must be a list")
        urls = []
    if isinstance(count, bool) or not isinstance(count, int):
        errors.append("count must be an integer")
    else:
        if count != len(planned):
            errors.append("count (%d) does not match len(planned_files) (%d)" % (count, len(planned)))
        if count != len(urls):
            errors.append("count (%d) does not match len(urls) (%d)" % (count, len(urls)))
    seen = set()
    for i, item in enumerate(planned):
        if not isinstance(item, str) or not item:
            errors.append("planned_files[%d] must be a non-empty string" % i)
        elif item in seen:
            errors.append("duplicate planned_files entry: %r" % item)
        else:
            seen.add(item)
    for i, url in enumerate(urls):
        if not isinstance(url, str):
            errors.append("urls[%d] must be a string" % i)
        elif not _is_valid_http_url(url):
            errors.append("urls[%d] is not a valid http/https URL: %r" % (i, url))
    return errors


def validate_file(path):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        return ["cannot read %r: %s" % (path, exc)]
    try:
        data = json.loads(text)
    except Exception as exc:
        return ["malformed JSON: %s" % exc]
    return validate_manifest(data)


def main(argv):
    args = argv[1:]
    if len(args) != 1:
        print("usage: python3 manifest_check.py manifest.json", file=sys.stderr)
        return 2
    path = args[0]
    if not os.path.isfile(path):
        print("manifest_check: no such file: %r" % path, file=sys.stderr)
        return 2
    errors = validate_file(path)
    if errors:
        for err in errors:
            print("manifest_check: " + err, file=sys.stderr)
        return 2
    print("ok manifest %s is valid" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
