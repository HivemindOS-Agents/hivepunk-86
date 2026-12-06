#!/usr/bin/env python3
"""Pipeline: Space-URLs file -> internally re-validated manifest.

Usage:
  python3 manifest_pipeline.py urls.txt

Reads exactly one file argument, never stdin, and reuses no external
files (all logic is in this single file). The input file has one
Hugging Face Space URL per line; blank lines and lines whose first
non-whitespace character is '#' are ignored. Every other line must be
a valid Space URL: https, host huggingface.co, path
/spaces/<owner>/<name>, valid segments, no credentials, query,
fragment or whitespace. Duplicates (case-insensitive on the canonical
Space id, including trailing-slash variants) are rejected.

On success it builds the dry-run manifest
  {"planned_files": ["hf-space-mcp-config-1.json", ...], "count": N, "urls": [...]}
then internally re-validates that manifest (exact keys, count ==
len(planned_files) == len(urls), no duplicate planned_files, every
url a valid http/https URL with a host, no whitespace/credentials).
Only a manifest that passes this internal re-validation is printed
to stdout; otherwise nothing is printed to stdout.

On any bad input (invalid/duplicate URL, empty list, unreadable or
missing file, wrong argument count, failed internal re-validation)
it prints the reason to stderr, prints nothing to stdout, writes
nothing, and exits 2. This pipeline never writes any file and never
uses the network.
"""
import json
import os
import re
import sys
from urllib.parse import urlparse

_SEGMENT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]*$")


def canonical_space_url(raw):
    url = (raw or "").strip()
    if not url:
        raise ValueError("Space URL is empty")
    if any(c.isspace() for c in url):
        raise ValueError("Space URL must not contain whitespace: %r" % url)
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValueError("Space URL must use https://: %r" % url)
    if parsed.username or parsed.password:
        raise ValueError("Space URL must not contain credentials: %r" % url)
    if (parsed.hostname or "").lower() != "huggingface.co":
        raise ValueError("not a Hugging Face URL: host must be huggingface.co: %r" % url)
    if parsed.query or parsed.fragment:
        raise ValueError("Space URL must not contain a query string or fragment: %r" % url)
    parts = [p for p in parsed.path.split("/") if p]
    if len(parts) != 3 or parts[0] != "spaces":
        raise ValueError("not a Space URL: expected /spaces/<owner>/<name>: %r" % url)
    owner, name = parts[1], parts[2]
    for label, seg in (("owner", owner), ("name", name)):
        if not _SEGMENT_RE.match(seg):
            raise ValueError("invalid Space %s segment %r in %r" % (label, seg, url))
    if owner.lower() == "spaces":
        raise ValueError("invalid Space owner segment %r" % owner)
    return "https://huggingface.co/spaces/" + owner + "/" + name


def parse_urls_text(text):
    urls = []
    seen = {}
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        try:
            canon = canonical_space_url(stripped)
        except ValueError as exc:
            raise ValueError("line %d: %s" % (lineno, exc))
        key = canon.lower()
        if key in seen:
            raise ValueError("line %d: duplicate Space URL %r (first seen at line %d)" % (lineno, canon, seen[key]))
        seen[key] = lineno
        urls.append(canon)
    if not urls:
        raise ValueError("no Space URLs found (empty list)")
    return urls


def build_manifest(urls):
    planned = ["hf-space-mcp-config-%d.json" % (i + 1) for i in range(len(urls))]
    return {"planned_files": planned, "count": len(urls), "urls": list(urls)}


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
    errors = []
    if not isinstance(data, dict):
        return ["manifest must be a JSON object"]
    expected = {"planned_files", "count", "urls"}
    keys = set(data.keys())
    if keys != expected:
        if expected - keys:
            errors.append("missing key(s): " + ", ".join(sorted(expected - keys)))
        if keys - expected:
            errors.append("unexpected key(s): " + ", ".join(sorted(keys - expected)))
        return errors
    planned, urls, count = data["planned_files"], data["urls"], data["count"]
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


def run_pipeline(text):
    urls = parse_urls_text(text)
    manifest = build_manifest(urls)
    errors = validate_manifest(manifest)
    if errors:
        raise ValueError("internal re-validation failed: " + "; ".join(errors))
    return manifest


def main(argv):
    args = argv[1:]
    if len(args) != 1:
        print("usage: python3 manifest_pipeline.py urls.txt", file=sys.stderr)
        return 2
    path = args[0]
    if not os.path.isfile(path):
        print("manifest_pipeline: no such file: %r" % path, file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print("manifest_pipeline: cannot read %r: %s" % (path, exc), file=sys.stderr)
        return 2
    try:
        manifest = run_pipeline(text)
    except ValueError as exc:
        print("manifest_pipeline: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
