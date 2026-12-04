#!/usr/bin/env python3
"""Prepare a prefilled leaderboard submission entry for a harness.

Usage:
  python3 harness_submission_entry.py HARNESS_NAME URL [--output FILE] [--force]
  python3 harness_submission_entry.py HARNESS_NAME URL --print [--json]
  python3 harness_submission_entry.py NAME URL --json
  python3 harness_submission_entry.py --check ENTRY_FILE [--json]

Writes a markdown entry file for maintainers to review. Everything
passed in is data: it is validated, escaped for markdown tables/headings,
and never executed or fetched. No network access is used.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

REQUIRED_FIELDS = ["harness_name", "harness_slug", "harness_url", "submission_status", "category", "license", "contact"]
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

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

def entry_data(name, url, output=None):
    name = validate_name(name)
    url = validate_url(url)
    return {"harness_name": name, "harness_slug": slugify(name), "harness_url": url, "required_fields": list(REQUIRED_FIELDS), "output": output}

def unescape_md(text):
    return text.replace("\\|", "|").replace("\\\\", "\\").strip()

def parse_fields(text):
    fields = {}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            # split above breaks on escaped pipes; use regex for field rows instead below
            m = re.match(r"^\|\s*([a-z_]+)\s*\|\s*(.*?)\s*\|$", line)
            if m and m.group(1) not in ("field", "---"):
                fields[m.group(1)] = unescape_md(m.group(2))
    return fields

def check_entry_text(text):
    errors = []
    warnings = []
    fields = parse_fields(text)
    for f in REQUIRED_FIELDS:
        if f not in fields:
            errors.append("missing required field: " + f)
        elif not fields[f]:
            errors.append("empty required field: " + f)
    name = fields.get("harness_name", "")
    slug = fields.get("harness_slug", "")
    url = fields.get("harness_url", "")
    if name:
        try:
            validate_name(name)
        except ValueError as exc:
            errors.append("harness_name invalid: " + str(exc))
    if slug:
        if not SLUG_RE.match(slug):
            errors.append("harness_slug is not a valid slug: " + slug)
        elif name:
            try:
                expected = slugify(name)
                if slug != expected:
                    errors.append("harness_slug '" + slug + "' does not match slugify(harness_name) '" + expected + "'")
            except ValueError as exc:
                errors.append(str(exc))
    if url:
        try:
            validate_url(url)
        except ValueError as exc:
            errors.append("harness_url invalid: " + str(exc))
    if "## Summary" not in text:
        errors.append("missing '## Summary' section")
    if "## Review checklist" not in text:
        errors.append("missing '## Review checklist' section")
    for f in REQUIRED_FIELDS:
        if f in fields and "TODO" in fields[f]:
            warnings.append("field still TODO: " + f)
    return {"ok": not errors, "fields": fields, "errors": errors, "warnings": warnings}

def check_file(path):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        return {"ok": False, "file": str(path), "fields": {}, "errors": ["cannot read file: " + str(exc)], "warnings": []}
    result = check_entry_text(text)
    result["file"] = str(path)
    return result

def _emit_json(obj):
    sys.stdout.write(json.dumps(obj, indent=2, sort_keys=True) + "\n")

def main(argv):
    args = list(argv[1:])
    output = None
    force = False
    as_print = False
    as_json = False
    check_path = None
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
        elif a == "--check":
            if i + 1 >= len(args):
                print("harness_submission_entry: --check needs a file", file=sys.stderr)
                return 2
            check_path = args[i + 1]
            i += 2
        elif a == "--force":
            force = True
            i += 1
        elif a == "--print":
            as_print = True
            i += 1
        elif a == "--json":
            as_json = True
            i += 1
        elif a.startswith("--"):
            print("harness_submission_entry: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            positional.append(a)
            i += 1
    if check_path is not None:
        if positional or output or as_print:
            print("harness_submission_entry: --check takes only an entry file", file=sys.stderr)
            return 2
        result = check_file(check_path)
        if as_json:
            _emit_json(result)
        else:
            for w in result["warnings"]:
                print("warn " + w)
            for e in result["errors"]:
                print("FAIL " + e)
            print(("ok " if result["ok"] else "FAIL ") + str(check_path))
        return 0 if result["ok"] else 2
    if len(positional) != 2:
        print("usage: python3 harness_submission_entry.py HARNESS_NAME URL [--output FILE] [--force] [--print] [--json]", file=sys.stderr)
        print("       python3 harness_submission_entry.py --check ENTRY_FILE [--json]", file=sys.stderr)
        return 2
    try:
        entry = build_entry(positional[0], positional[1])
        data = entry_data(positional[0], positional[1])
    except ValueError as exc:
        print("harness_submission_entry: " + str(exc), file=sys.stderr)
        return 2
    if as_json and not as_print and output is None:
        _emit_json(data)
        return 0
    if as_print:
        if as_json:
            _emit_json(data)
        else:
            sys.stdout.write(entry)
        return 0
    if output is None:
        output = slugify(positional[0].strip()) + "-submission.md"
    data["output"] = output
    path = Path(output)
    if path.exists() and not force:
        print("harness_submission_entry: " + str(path) + " exists (use --force to overwrite)", file=sys.stderr)
        return 2
    try:
        path.write_text(entry, encoding="utf-8")
    except OSError as exc:
        print("harness_submission_entry: cannot write " + str(path) + ": " + str(exc), file=sys.stderr)
        return 2
    if as_json:
        _emit_json(data)
    else:
        print("wrote " + str(path))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
