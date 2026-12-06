#!/usr/bin/env python3
"""Convert a list of Space URLs to a dry-run manifest.

Usage:
  python3 space_urls_to_manifest.py urls.txt

Reads exactly one file argument, never stdin. The file has one Space
URL per line. Blank lines and lines whose first non-whitespace
character is '#' are ignored. Every other line must be a valid
Hugging Face Space URL:
  - scheme https, host huggingface.co, no credentials, no query/fragment,
    no whitespace inside the URL
  - path /spaces/<owner>/<name> with valid owner/name segments
Duplicates (case-insensitive on the canonical Space id) are rejected.

On success prints only a JSON manifest to stdout:
  {"planned_files": ["hf-space-mcp-config-1.json", ...], "count": N, "urls": [...]}
planned_files are hf-space-mcp-config-<n>.json with n starting at 1 in
input order, urls are canonical Space URLs in input order, and count
is their shared length. This matches the {planned_files,count,urls}
shape of hf-space-mcp-config --dry-run --json.

On any bad input (invalid/duplicate URL, empty list, unreadable or
missing file, wrong argument count) prints a message to stderr,
prints nothing to stdout, writes nothing, and exits 2. This tool
never writes any file and never uses the network.
"""
import json
import os
import re
import sys
from urllib.parse import urlparse

_SEGMENT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]*$")


def canonical_space_url(raw):
    """Return canonical URL or raise ValueError."""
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
    """Return list of canonical urls in input order or raise ValueError."""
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


def main(argv):
    args = argv[1:]
    if len(args) != 1:
        print("usage: python3 space_urls_to_manifest.py urls.txt", file=sys.stderr)
        return 2
    path = args[0]
    if not os.path.isfile(path):
        print("space_urls_to_manifest: no such file: %r" % path, file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print("space_urls_to_manifest: cannot read %r: %s" % (path, exc), file=sys.stderr)
        return 2
    try:
        urls = parse_urls_text(text)
    except ValueError as exc:
        print("space_urls_to_manifest: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(build_manifest(urls), indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
