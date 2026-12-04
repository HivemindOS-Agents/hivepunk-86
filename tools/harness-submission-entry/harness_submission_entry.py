#!/usr/bin/env python3
"""Prepare a prefilled leaderboard submission entry for a harness.

Usage:
  python3 harness_submission_entry.py HARNESS_NAME URL [--output FILE] [--force]
  python3 harness_submission_entry.py HARNESS_NAME URL --print [--json]
  python3 harness_submission_entry.py NAME URL --json
  python3 harness_submission_entry.py --check ENTRY_FILE [--json]
  python3 harness_submission_entry.py --batch INPUT.jsonl|INPUT.csv --output-dir DIR [--force] [--json]

Writes a markdown entry file for maintainers to review. Everything
passed in is data: it is validated, escaped for markdown tables/headings,
and never executed or fetched. No network access is used. Batch mode
validates every row before writing any file, so a bad row, a duplicate
slug, or an existing target (without --force) exits 2 and writes nothing.
"""
import csv
import io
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

def _pick(row, keys, lineno, label):
    for k in keys:
        v = row.get(k)
        if v is not None and str(v).strip() != "":
            return str(v).strip()
    raise ValueError(label + " row " + str(lineno) + ": missing " + "/".join(keys))

def read_batch_rows(path):
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError("cannot read batch file: " + str(exc))
    suffix = p.suffix.lower()
    rows = []
    if suffix in (".jsonl", ".json"):
        for lineno, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError("batch line " + str(lineno) + ": invalid JSON: " + str(exc))
            if not isinstance(obj, dict):
                raise ValueError("batch line " + str(lineno) + ": row must be a JSON object")
            name = _pick(obj, ("name", "harness_name"), lineno, "batch")
            url = _pick(obj, ("url", "harness_url"), lineno, "batch")
            rows.append((name, url, lineno))
    elif suffix == ".csv":
        reader = csv.DictReader(io.StringIO(text))
        if reader.fieldnames is None:
            raise ValueError("batch CSV has no header row")
        headers = [h.strip() if h else "" for h in reader.fieldnames]
        if not ("name" in headers or "harness_name" in headers) or not ("url" in headers or "harness_url" in headers):
            raise ValueError("batch CSV header must contain name/harness_name and url/harness_url, got: " + ",".join(headers))
        for lineno, raw in enumerate(reader, 2):
            if raw is None:
                continue
            row = {(k.strip() if k else ""): v for k, v in raw.items()}
            if all(v is None or str(v).strip() == "" for v in row.values()):
                continue
            name = _pick(row, ("name", "harness_name"), lineno, "batch CSV")
            url = _pick(row, ("url", "harness_url"), lineno, "batch CSV")
            rows.append((name, url, lineno))
    else:
        raise ValueError("batch file must be .jsonl, .json or .csv, got: " + str(path))
    if not rows:
        raise ValueError("batch file contains no rows")
    return rows

def run_batch(batch_path, out_dir, force, as_json):
    try:
        rows = read_batch_rows(batch_path)
    except ValueError as exc:
        print("harness_submission_entry: " + str(exc), file=sys.stderr)
        return 2
    prepared = []
    seen = {}
    for name, url, lineno in rows:
        try:
            entry = build_entry(name, url)
            data = entry_data(name, url)
        except ValueError as exc:
            print("harness_submission_entry: batch row " + str(lineno) + ": " + str(exc), file=sys.stderr)
            return 2
        slug = data["harness_slug"]
        if slug in seen:
            print("harness_submission_entry: duplicate slug '" + slug + "' for rows " + str(seen[slug]) + " and " + str(lineno) + " (duplicate targets are refused)", file=sys.stderr)
            return 2
        seen[slug] = lineno
        out_path = Path(out_dir) / (slug + "-submission.md")
        data["output"] = str(out_path)
        data["row"] = lineno
        prepared.append((out_path, entry, data))
    if Path(out_dir).exists() and not Path(out_dir).is_dir():
        print("harness_submission_entry: --output-dir is not a directory: " + str(out_dir), file=sys.stderr)
        return 2
    if not force:
        for out_path, entry, data in prepared:
            if out_path.exists():
                print("harness_submission_entry: " + str(out_path) + " exists (use --force to overwrite)", file=sys.stderr)
                return 2
    try:
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        for out_path, entry, data in prepared:
            out_path.write_text(entry, encoding="utf-8")
    except OSError as exc:
        print("harness_submission_entry: cannot write batch output in " + str(out_dir) + ": " + str(exc), file=sys.stderr)
        return 2
    if as_json:
        _emit_json({"batch": str(batch_path), "output_dir": str(out_dir), "count": len(prepared), "entries": [d for _, _, d in prepared]})
    else:
        for out_path, entry, data in prepared:
            print("wrote " + str(out_path))
    return 0

def _emit_json(obj):
    sys.stdout.write(json.dumps(obj, indent=2, sort_keys=True) + "\n")

def main(argv):
    args = list(argv[1:])
    output = None
    out_dir = None
    batch = None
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
        elif a == "--output-dir":
            if i + 1 >= len(args):
                print("harness_submission_entry: --output-dir needs a path", file=sys.stderr)
                return 2
            out_dir = args[i + 1]
            i += 2
        elif a == "--batch":
            if i + 1 >= len(args):
                print("harness_submission_entry: --batch needs an input file", file=sys.stderr)
                return 2
            batch = args[i + 1]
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
    if batch is not None:
        if positional or output or check_path or as_print or out_dir is None:
            print("usage: python3 harness_submission_entry.py --batch INPUT.jsonl|INPUT.csv --output-dir DIR [--force] [--json]", file=sys.stderr)
            return 2
        return run_batch(batch, out_dir, force, as_json)
    if out_dir is not None:
        print("harness_submission_entry: --output-dir needs --batch", file=sys.stderr)
        return 2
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
        print("       python3 harness_submission_entry.py --batch INPUT.jsonl|INPUT.csv --output-dir DIR [--force] [--json]", file=sys.stderr)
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
