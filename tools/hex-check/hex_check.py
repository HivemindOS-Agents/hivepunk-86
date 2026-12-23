"""Validate hex-list files or stdin.

One even-length hex string per non-blank line, optional 0x prefix.
Duplicates are detected on the normalised value (lowercase, with
any 0x/0X prefix removed), so 0xAB and ab are duplicates.
Exit 0 = all valid, 1 = invalid or duplicate lines, 2 = bad
arguments or missing/unreadable input. No traceback is shown.
"""
import argparse
import json
import re
from pathlib import Path

HEX_RE = re.compile(r"^(?:0[xX])?[0-9a-fA-F]+$")


def normalise(value):
    text = value.strip()
    body = text[2:] if text[:2].lower() == "0x" else text
    return body.lower()


def _reason(stripped):
    body = stripped[2:] if stripped[:2].lower() == "0x" else stripped
    if body == "":
        return "empty hex string"
    if any(ch.isspace() for ch in stripped):
        return "contains whitespace"
    if re.search(r"[^0-9a-fA-F]", body):
        return "invalid hex characters"
    if len(body) % 2 != 0:
        return "odd-length hex string"
    return "invalid hex string"


def validate_lines(lines, source="<stdin>"):
    entries = []
    invalid = []
    duplicates = []
    seen = {}
    total = 0
    for number, raw in enumerate(lines, 1):
        stripped = raw.strip()
        if stripped == "":
            continue
        total += 1
        normalised = normalise(stripped)
        if not HEX_RE.match(stripped) or len(normalised) % 2 != 0:
            invalid.append({
                "file": source,
                "line": number,
                "value": stripped,
                "reason": _reason(stripped),
            })
            continue
        if normalised in seen:
            duplicates.append({
                "file": source,
                "line": number,
                "value": stripped,
                "normalized": normalised,
                "first_line": seen[normalised],
            })
            continue
        seen[normalised] = number
        entries.append({
            "file": source,
            "line": number,
            "value": stripped,
            "normalized": normalised,
        })
    return {
        "valid": not invalid and not duplicates,
        "valid_count": len(entries),
        "total_nonblank": total,
        "entries": entries,
        "duplicates": duplicates,
        "invalid": invalid,
    }


def _stdin_lines():
    lines = []
    while True:
        try:
            lines.append(input())
        except EOFError:
            break
    return lines


def _render(result, as_json):
    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True))
        return
    for entry in result["entries"]:
        print(f"{entry['file']}:{entry['line']}: ok {entry['value']}")
    for item in result["invalid"]:
        print(f"{item['file']}:{item['line']}: invalid {item['value']!r} ({item['reason']})")
    for item in result["duplicates"]:
        print(f"{item['file']}:{item['line']}: duplicate {item['value']!r} (first on line {item['first_line']})")
    verdict = "valid" if result["valid"] else "invalid"
    print(f"{verdict}: {result['valid_count']} valid, "
          f"{len(result['invalid'])} invalid, "
          f"{len(result['duplicates'])} duplicate, "
          f"{result['total_nonblank']} non-blank")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate hex-list files or stdin, one hex string per line.")
    parser.add_argument("paths", nargs="*", help="input files (default: stdin)")
    parser.add_argument("--json", action="store_true", help="output JSON with sorted keys")
    args = parser.parse_args(argv)
    combined = {
        "valid": True,
        "valid_count": 0,
        "total_nonblank": 0,
        "entries": [],
        "duplicates": [],
        "invalid": [],
    }
    sources = []
    if args.paths:
        for path in args.paths:
            sources.append((path, None))
    else:
        sources.append(("<stdin>", _stdin_lines()))
    for source, lines in sources:
        if lines is None:
            try:
                lines = Path(source).read_text(encoding="utf-8").splitlines()
            except OSError as exc:
                print(f"error: cannot read {source}: {exc.strerror or exc}")
                return 2
            except ValueError as exc:
                print(f"error: cannot read {source}: {exc}")
                return 2
        result = validate_lines(lines, source)
        combined["valid_count"] += result["valid_count"]
        combined["total_nonblank"] += result["total_nonblank"]
        combined["entries"].extend(result["entries"])
        combined["duplicates"].extend(result["duplicates"])
        combined["invalid"].extend(result["invalid"])
        combined["valid"] = combined["valid"] and result["valid"]
    _render(combined, args.json)
    return 0 if combined["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
