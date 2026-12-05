#!/usr/bin/env python3
"""Generate an MCP client config for a public Hugging Face Space.

Usage:
  python3 hf_space_mcp_config.py https://huggingface.co/spaces/<owner>/<name>
  python3 hf_space_mcp_config.py https://huggingface.co/spaces/<owner>/<name> --json
  python3 hf_space_mcp_config.py --batch rows.jsonl --output-dir out [--force] [--json] [--dry-run]
  python3 hf_space_mcp_config.py --batch rows.csv --output-dir out [--force] [--json] [--dry-run]
  python3 hf_space_mcp_config.py --batch-stdin --output-dir out [--force] [--json] [--dry-run] < rows.jsonl

Default single mode prints the JSON config followed by a verification
checklist. --json prints only JSON. No network access is used; URLs are
validated as data and never fetched. Non-HF hosts, non-Space paths,
non-https schemes and URLs with credentials exit 2.

Batch mode reads .jsonl/.ndjson (each non-blank line is a JSON string URL,
a bare http(s) URL, or an object with "url"/"space_url") or .csv (header
must contain "url" or "space_url"). --batch-stdin reads the same JSONL
format from standard input instead of a file. Every row is validated
before anything is written; any bad row, duplicate Space id
(case-insensitive) or duplicate output filename, malformed JSON,
unsupported format, or existing target without --force exits 2 and
writes nothing. On success it writes one <owner>-<name>.mcp.json per
Space into --output-dir (created if needed).

--dry-run validates exactly as a real batch run and prints the planned
files/count without writing anything (and without creating --output-dir).
With --dry-run, existing targets do not cause refusal; the plan is printed
anyway. --dry-run may be used without --output-dir, in which case planned
filenames are printed without a directory prefix and output_dir is null
in --json output. --dry-run with --batch reads the batch file (never
stdin); --dry-run with --batch-stdin reads stdin.

Live MCP badge / SSE endpoint behaviour is UNTESTED by this tool.
"""
import csv
import io
import json
import os
import re
import sys
from urllib.parse import urlparse

_SEGMENT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")


def parse_space_url(url):
    url = (url or "").strip()
    if not url:
        raise ValueError("Space URL is empty")
    if any(c.isspace() for c in url):
        raise ValueError("Space URL must not contain whitespace")
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValueError("Space URL must use https:// (got scheme %r)" % (parsed.scheme or "none"))
    if parsed.username or parsed.password:
        raise ValueError("Space URL must not contain credentials")
    if (parsed.hostname or "").lower() != "huggingface.co":
        raise ValueError("not a Hugging Face URL: host must be huggingface.co, got %r" % (parsed.hostname or ""))
    if parsed.query or parsed.fragment:
        raise ValueError("Space URL must not contain a query string or fragment")
    path = parsed.path.rstrip("/")
    parts = [p for p in path.split("/") if p]
    if len(parts) != 3 or parts[0] != "spaces":
        raise ValueError("not a Space URL: expected path /spaces/<owner>/<name>, got %r" % (parsed.path or "/"))
    owner, name = parts[1], parts[2]
    for label, seg in (("owner", owner), ("name", name)):
        if not _SEGMENT_RE.match(seg):
            raise ValueError("invalid Space %s segment %r: use letters, digits, '.', '_' or '-' and start with a letter or digit" % (label, seg))
    if owner.lower() in ("spaces",):
        raise ValueError("invalid Space owner segment %r" % owner)
    return owner, name


def space_subdomain(owner, name):
    slug = (owner + "-" + name).lower()
    slug = slug.replace("_", "-").replace(".", "-")
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug


def build_config(url):
    owner, name = parse_space_url(url)
    space_id = owner + "/" + name
    space_url = "https://huggingface.co/spaces/" + space_id
    mcp_url = "https://" + space_subdomain(owner, name) + ".hf.space/gradio_api/mcp/sse"
    return {
        "mcpServers": {
            space_id: {
                "url": mcp_url,
                "transport": "sse",
                "space_id": space_id,
                "space_url": space_url,
            }
        }
    }


def build_checklist(config):
    entry = next(iter(config["mcpServers"].values()))
    lines = [
        "Verification checklist for " + entry["space_id"] + ":",
        "",
        "- [ ] Space is public and the MCP badge is visible on the Space page (" + entry["space_url"] + ")",
        "- [ ] MCP endpoint responds at " + entry["url"],
        "- [ ] Paste the JSON above into your MCP client config and restart/reload the client",
        "- [ ] Make one harmless test call and confirm the Space tool appears",
        "- [ ] If the Space needs a token, add it via your client's auth settings - never paste a token into this tool",
        "- [ ] This checklist was generated offline; live badge/SSE behaviour is UNTESTED (see README.md)",
        "",
    ]
    return "\n".join(lines)


def _url_from_obj(obj, lineno):
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        for key in ("url", "space_url"):
            if key in obj and obj[key] is not None:
                return str(obj[key])
        raise ValueError("row %d: JSON object must contain 'url' or 'space_url'" % lineno)
    raise ValueError("row %d: JSONL line must be a string URL or an object with 'url'/'space_url'" % lineno)


def parse_jsonl_text(text):
    rows = []
    for lineno, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception as exc:
            # Accept a bare URL per line (e.g. a plain list of Space URLs
            # in a .jsonl file, as used by the --dry-run file tests).
            # URL scheme/host are case-insensitive, so accept an
            # uppercase scheme here; plan_batch still validates it
            # (https-only, huggingface.co, /spaces/<owner>/<name>).
            # Anything else that is not valid JSON is still malformed.
            if line.lower().startswith(("http://", "https://")):
                obj = line
            else:
                raise ValueError("row %d: malformed JSON (%s)" % (lineno, exc))
        rows.append((lineno, _url_from_obj(obj, lineno)))
    if not rows:
        raise ValueError("batch input contains no rows")
    return rows


def load_batch_rows(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".jsonl", ".ndjson"):
        with open(path, encoding="utf-8") as fh:
            return parse_jsonl_text(fh.read())
    if ext == ".csv":
        rows = []
        with open(path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if not reader.fieldnames:
                raise ValueError("CSV input has no header row")
            header = {str(h).strip().lower(): h for h in reader.fieldnames if h is not None}
            column = None
            for candidate in ("url", "space_url"):
                if candidate in header:
                    column = header[candidate]
                    break
            if column is None:
                raise ValueError("CSV header must contain 'url' or 'space_url' (got %r)" % (reader.fieldnames,))
            for lineno, row in enumerate(reader, 2):
                values = [v for k, v in row.items() if k is not None]
                if all(v is None or str(v).strip() == "" for v in values):
                    continue
                if None in row and row[None]:
                    raise ValueError("row %d: too many columns" % lineno)
                value = row.get(column)
                if value is None or str(value).strip() == "":
                    raise ValueError("row %d: missing URL in column %r" % (lineno, column))
                rows.append((lineno, str(value)))
        if not rows:
            raise ValueError("batch input contains no rows")
        return rows
    raise ValueError("unsupported batch format %r: use .jsonl/.ndjson or .csv" % ext)


def plan_batch(rows):
    planned = []
    seen_ids = {}
    seen_files = {}
    for lineno, raw in rows:
        try:
            owner, name = parse_space_url(raw)
        except ValueError as exc:
            raise ValueError("row %d: %s" % (lineno, exc))
        space_id = owner + "/" + name
        key = space_id.lower()
        if key in seen_ids:
            raise ValueError("row %d: duplicate Space %r (first seen at row %d)" % (lineno, space_id, seen_ids[key]))
        filename = space_subdomain(owner, name) + ".mcp.json"
        if filename in seen_files:
            raise ValueError("row %d: duplicate output filename %r for Space %r (first seen at row %d)" % (lineno, filename, space_id, seen_files[filename]))
        seen_ids[key] = lineno
        seen_files[filename] = lineno
        config = build_config(raw)
        planned.append({"space_id": space_id, "filename": filename, "content": json.dumps(config, indent=2, sort_keys=True) + "\n"})
    return planned


def run_batch(batch_path=None, output_dir=None, force=False, dry_run=False, stdin_text=None, use_stdin=False):
    if use_stdin:
        if stdin_text is None:
            stdin_text = sys.stdin.read()
        try:
            rows = parse_jsonl_text(stdin_text)
            planned = plan_batch(rows)
        except ValueError as exc:
            print("hf_space_mcp_config: batch-stdin: " + str(exc), file=sys.stderr)
            return 2
    else:
        if not dry_run and not output_dir:
            print("hf_space_mcp_config: --batch requires --output-dir DIR", file=sys.stderr)
            return 2
        try:
            rows = load_batch_rows(batch_path)
            planned = plan_batch(rows)
        except ValueError as exc:
            print("hf_space_mcp_config: batch: " + str(exc), file=sys.stderr)
            return 2
        except OSError as exc:
            print("hf_space_mcp_config: batch: cannot read %r: %s" % (batch_path, exc), file=sys.stderr)
            return 2
    if output_dir and os.path.exists(output_dir) and not os.path.isdir(output_dir):
        print("hf_space_mcp_config: --output-dir %r exists and is not a directory" % output_dir, file=sys.stderr)
        return 2
    if use_stdin and not dry_run and not output_dir:
        print("hf_space_mcp_config: --batch-stdin requires --output-dir DIR (or use --dry-run)", file=sys.stderr)
        return 2
    targets = [os.path.join(output_dir, p["filename"]) if output_dir else p["filename"] for p in planned]
    if dry_run:
        return planned, targets
    if not force:
        existing = [t for t in targets if os.path.exists(t)]
        if existing:
            print("hf_space_mcp_config: batch: refusing to overwrite existing file(s) without --force: " + ", ".join(existing), file=sys.stderr)
            return 2
    try:
        os.makedirs(output_dir, exist_ok=True)
        for plan, target in zip(planned, targets):
            with open(target, "w", encoding="utf-8") as fh:
                fh.write(plan["content"])
    except OSError as exc:
        print("hf_space_mcp_config: batch: cannot write output: %s" % exc, file=sys.stderr)
        return 2
    return planned, targets


def main(argv):
    args = list(argv[1:])
    as_json = False
    force = False
    dry_run = False
    batch_path = None
    output_dir = None
    use_stdin = False
    positional = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            as_json = True
        elif a == "--force":
            force = True
        elif a == "--dry-run":
            dry_run = True
        elif a == "--batch-stdin":
            use_stdin = True
        elif a == "--batch":
            i += 1
            if i >= len(args):
                print("hf_space_mcp_config: --batch requires a file argument", file=sys.stderr)
                return 2
            batch_path = args[i]
        elif a == "--output-dir":
            i += 1
            if i >= len(args):
                print("hf_space_mcp_config: --output-dir requires a directory argument", file=sys.stderr)
                return 2
            output_dir = args[i]
        elif a.startswith("--"):
            print("hf_space_mcp_config: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            positional.append(a)
        i += 1
    if batch_path is not None and use_stdin:
        print("hf_space_mcp_config: --batch and --batch-stdin are mutually exclusive", file=sys.stderr)
        return 2
    if output_dir is not None and batch_path is None and not use_stdin:
        print("hf_space_mcp_config: --output-dir is only valid with --batch or --batch-stdin", file=sys.stderr)
        return 2
    if force and dry_run:
        print("hf_space_mcp_config: --force has no effect with --dry-run (nothing is written)", file=sys.stderr)
        return 2
    if batch_path is not None or use_stdin:
        if positional:
            print("hf_space_mcp_config: batch modes take no positional URL argument", file=sys.stderr)
            return 2
        result = run_batch(batch_path=batch_path, output_dir=output_dir, force=force, dry_run=dry_run, use_stdin=use_stdin)
        if isinstance(result, int):
            return result
        planned, targets = result
        if dry_run:
            if as_json:
                summary = {"count": len(planned), "dry_run": True, "output_dir": output_dir, "files": [os.path.basename(t) for t in targets], "space_ids": [p["space_id"] for p in planned]}
                sys.stdout.write(json.dumps(summary, indent=2, sort_keys=True) + "\n")
            else:
                for plan, target in zip(planned, targets):
                    sys.stdout.write("would write %s -> %s\n" % (plan["space_id"], target))
                if output_dir:
                    sys.stdout.write("dry-run: would write %d config file(s) to %s (nothing written)\n" % (len(planned), output_dir))
                else:
                    sys.stdout.write("dry-run: would write %d config file(s) (nothing written)\n" % len(planned))
            return 0
        if as_json:
            summary = {"count": len(planned), "output_dir": output_dir, "files": [os.path.basename(t) for t in targets], "space_ids": [p["space_id"] for p in planned]}
            sys.stdout.write(json.dumps(summary, indent=2, sort_keys=True) + "\n")
        else:
            for plan, target in zip(planned, targets):
                sys.stdout.write("ok %s -> %s\n" % (plan["space_id"], target))
            sys.stdout.write("wrote %d config file(s) to %s\n" % (len(planned), output_dir))
        return 0
    if len(positional) != 1:
        print("usage: python3 hf_space_mcp_config.py https://huggingface.co/spaces/<owner>/<name> [--json]", file=sys.stderr)
        print("   or: python3 hf_space_mcp_config.py --batch rows.jsonl|rows.csv --output-dir DIR [--force] [--json] [--dry-run]", file=sys.stderr)
        print("   or: python3 hf_space_mcp_config.py --batch-stdin --output-dir DIR [--force] [--json] [--dry-run] < rows.jsonl", file=sys.stderr)
        return 2
    try:
        config = build_config(positional[0])
    except ValueError as exc:
        print("hf_space_mcp_config: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(config, indent=2, sort_keys=True) + "\n")
    if not as_json:
        sys.stdout.write("\n---\n\n" + build_checklist(config))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
