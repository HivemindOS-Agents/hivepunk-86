#!/usr/bin/env python3
"""Prepare a prefilled leaderboard submission entry for a harness.

Usage:
  python3 harness_submission_entry.py HARNESS_NAME URL [--output FILE] [--force]
  python3 harness_submission_entry.py HARNESS_NAME URL --print

Writes a markdown entry file for maintainers to review. Everything
passed in is data: it is validated, escaped for markdown tables/headings,
and never executed or fetched. No network access is used.
"""
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

def slugify(name):
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    slug = re.sub(r"-+", "-", slug)
    if not slug:
        raise ValueError("harness name must contain at least one letter or digit")
    return slug

def validate_name(name):
    name = (name or "").strip()
    if not name:
        raise ValueError("harness name is empty")
    if len(name) > 120:
        raise ValueError("harness name is longer than 120 characters")
    if any(ord(c) < 32 for c in name):
        raise ValueError("harness name contains control characters")
    return name

def validate_url(url):
    url = (url or "").strip()
    if not url:
        raise ValueError("URL is empty")
    if any(c.isspace() for c in url):
        raise ValueError("URL must not contain whitespace")
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("URL must be an http:// or https:// URL with a host")
    if parsed.username or parsed.password:
        raise ValueError("URL must not contain credentials")
    return url

def escape_md(text):
    return text.replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").replace("\r", " ")

def build_entry(name, url):
    name = validate_name(name)
    url = validate_url(url)
    slug = slugify(name)
    safe_name = escape_md(name)
    lines = [
        "# Leaderboard submission entry - " + safe_name,
        "",
        "Prepared for maintainer review. Edit TODO fields before submitting;",
        "do not submit this file unchanged.",
        "",
        "| field | value |",
        "| --- | --- |",
        "| harness_name | " + safe_name + " |",
        "| harness_slug | " + slug + " |",
        "| harness_url | " + escape_md(url) + " |",
        "| submission_status | TODO: draft - maintainer review pending |",
        "| category | TODO: fill in |",
        "| license | TODO: fill in |",
        "| contact | TODO: fill in |",
        "",
        "## Summary",
        "",
        "TODO: one-paragraph description of " + safe_name + ".",
        "",
        "## Review checklist",
        "",
        "- [ ] Harness name and URL verified by submitter",
        "- [ ] License confirmed",
        "- [ ] Evaluation method / benchmark details added",
        "- [ ] Maintainer approval recorded",
        "",
        "Source URL: " + url,
        "",
    ]
    return "\n".join(lines)

def main(argv):
    args = list(argv[1:])
    output = None
    force = False
    as_print = False
    positional = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--output":
            if i + 1 >= len(args):
                print("harness_submission_entry: --output needs a path", file=sys.stderr)
                return 2
            output = args[i + 1]
            i += 2
        elif a == "--force":
            force = True
            i += 1
        elif a == "--print":
            as_print = True
            i += 1
        elif a.startswith("--"):
            print("harness_submission_entry: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            positional.append(a)
            i += 1
    if len(positional) != 2:
        print("usage: python3 harness_submission_entry.py HARNESS_NAME URL [--output FILE] [--force] [--print]", file=sys.stderr)
        return 2
    try:
        entry = build_entry(positional[0], positional[1])
    except ValueError as exc:
        print("harness_submission_entry: " + str(exc), file=sys.stderr)
        return 2
    if as_print:
        sys.stdout.write(entry)
        return 0
    if output is None:
        output = slugify(positional[0].strip()) + "-submission.md"
    path = Path(output)
    if path.exists() and not force:
        print("harness_submission_entry: " + str(path) + " exists (use --force to overwrite)", file=sys.stderr)
        return 2
    try:
        path.write_text(entry, encoding="utf-8")
    except OSError as exc:
        print("harness_submission_entry: cannot write " + str(path) + ": " + str(exc), file=sys.stderr)
        return 2
    print("wrote " + str(path))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
