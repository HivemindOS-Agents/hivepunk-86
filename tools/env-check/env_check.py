"""Validate .env files or stdin. Stdlib only."""
import argparse
import json
import re
import sys

KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _parse_value(raw):
    value = raw.strip()
    if value == "":
        return True, ""
    first = value[0]
    if first == '"' or first == "'":
        if len(value) >= 2 and value[-1] == first:
            return True, value[1:-1]
        return False, "unterminated quoted value"
    if first == "'" or first == '"':
        return False, "unterminated quoted value"
    return True, value


def parse_text(text, source="<stdin>"):
    errors = []
    keys = []
    seen = {}
    duplicates = []
    lines = text.splitlines()
    for index, raw_line in enumerate(lines):
        line_no = index + 1
        stripped = raw_line.strip()
        if stripped == "":
            continue
        if stripped.startswith("#"):
            continue
        entry = stripped
        if entry.startswith("export "):
            entry = entry[7:].lstrip()
        if "=" not in entry:
            errors.append({"line": line_no, "message": "invalid line: expected KEY=VALUE", "text": raw_line})
            continue
        key, _, raw_value = entry.partition("=")
        key = key.strip()
        if key == "":
            errors.append({"line": line_no, "message": "invalid line: empty key", "text": raw_line})
            continue
        if KEY_RE.match(key) is None:
            errors.append({"line": line_no, "message": "invalid key: " + key, "text": raw_line})
            continue
        ok, value_or_msg = _parse_value(raw_value)
        if not ok:
            errors.append({"line": line_no, "message": value_or_msg, "text": raw_line})
            continue
        if key in seen:
            duplicates.append(key)
            errors.append({"line": line_no, "message": "duplicate key: " + key + " (first defined on line " + str(seen[key]) + ")", "text": raw_line})
            continue
        seen[key] = line_no
        keys.append(key)
    result = {
        "source": source,
        "valid": len(errors) == 0,
        "keys": sorted(keys),
        "key_count": len(keys),
        "duplicates": sorted(duplicates),
        "errors": errors,
        "line_count": len(lines),
    }
    return result


def _read_source(path):
    if path is None or path == "-":
        return sys.stdin.read(), "<stdin>"
    handle = open(path, "r", encoding="utf-8")
    try:
        return handle.read(), path
    finally:
        handle.close()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="env_check.py", description="Validate .env files or stdin.")
    parser.add_argument("path", nargs="?", help="path to .env file, or '-' / omitted for stdin")
    parser.add_argument("--json", action="store_true", help="print result as JSON with sorted keys")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        if isinstance(code, int):
            return code
        return 2
    try:
        text, source = _read_source(args.path)
    except (OSError, UnicodeError) as exc:
        sys.stderr.write("error: cannot read " + str(args.path) + ": " + str(exc) + "\n")
        return 2
    result = parse_text(text, source)
    if args.json:
        sys.stdout.write(json.dumps(result, sort_keys=True) + "\n")
    elif result["valid"]:
        sys.stdout.write(source + ": valid (" + str(result["key_count"]) + " keys)\n")
    else:
        for err in result["errors"]:
            sys.stdout.write(source + ":" + str(err["line"]) + ": " + err["message"] + "\n")
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
