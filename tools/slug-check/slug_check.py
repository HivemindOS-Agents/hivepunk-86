"""Validate slug-list files or stdin (stdlib only)."""
import argparse
import json
import re
import sys
from pathlib import Path

PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def validate_text(text):
    slugs = []
    errors = []
    seen = {}
    lines = text.splitlines()
    for index, raw in enumerate(lines, start=1):
        slug = raw.strip()
        if slug == "":
            continue
        if PATTERN.match(slug) is None:
            errors.append({"line": index, "message": "invalid slug", "slug": slug})
            continue
        if slug in seen:
            errors.append({"line": index, "message": "duplicate slug", "slug": slug})
            continue
        seen[slug] = index
        slugs.append(slug)
    if not slugs and not errors:
        errors.append({"line": 0, "message": "no slugs found", "slug": ""})
    return {
        "count": len(slugs),
        "errors": errors,
        "slugs": slugs,
        "valid": len(errors) == 0,
    }


def build_parser():
    parser = argparse.ArgumentParser(description="Validate slug-list files (one slug per non-blank line).")
    parser.add_argument("files", nargs="*", help="slug-list files; reads stdin if none")
    parser.add_argument("--json", action="store_true", help="emit JSON with sorted keys")
    return parser


def main(argv=None):
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        if isinstance(code, int):
            return code
        return 2
    try:
        if args.files:
            parts = []
            for name in args.files:
                parts.append(Path(name).read_text(encoding="utf-8"))
            text = "\n".join(parts)
        else:
            text = sys.stdin.read()
    except (OSError, UnicodeError) as exc:
        print(f"error: cannot read input: {exc}", file=sys.stderr)
        return 2
    result = validate_text(text)
    if args.json:
        print(json.dumps(result, sort_keys=True, indent=2))
    elif result["valid"]:
        print(f"OK: {result['count']} slug(s)")
    else:
        for error in result["errors"]:
            print(f"line {error['line']}: {error['message']}: {error['slug']!r}")
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
