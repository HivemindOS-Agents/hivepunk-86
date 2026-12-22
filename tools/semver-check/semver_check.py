import argparse
import json
import re
import sys

_NUM = r"0|[1-9][0-9]*"
_IDENT = r"[0-9A-Za-z-]+"
_PRERELEASE_IDENT = r"(?:[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*|0|[1-9][0-9]*)"
_PATTERN = re.compile(
    r"^v?(" + _NUM + r")\.(" + _NUM + r")\.(" + _NUM + r")"
    r"(?:-(" + _PRERELEASE_IDENT + r"(?:\." + _PRERELEASE_IDENT + r")*))?"
    r"(?:\+(" + _IDENT + r"(?:\." + _IDENT + r")*))?$"
)


def normalize(version):
    text = version.strip()
    if text.startswith("v") or text.startswith("V"):
        return text[1:]
    return text


def is_valid_semver(version):
    text = version.strip()
    if not text or any(ch.isspace() for ch in text):
        return False
    return _PATTERN.match(text) is not None


def validate_text(text, source="<stdin>"):
    versions = []
    errors = []
    seen = {}
    total = 0
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        total += 1
        if not is_valid_semver(line):
            errors.append({"line": number, "content": line, "type": "invalid", "reason": "not a strict semantic version"})
            continue
        key = normalize(line)
        if key in seen:
            errors.append({"line": number, "content": line, "type": "duplicate", "reason": "duplicate of line " + str(seen[key])})
            continue
        seen[key] = number
        versions.append(key)
    if total == 0:
        errors.append({"line": 0, "content": "", "type": "invalid", "reason": "no versions found"})
    return {
        "count": len(versions),
        "errors": errors,
        "source": source,
        "valid": not errors,
        "versions": versions,
    }


def _parser():
    parser = argparse.ArgumentParser(prog="semver_check.py", description="Validate a list of semantic versions, one per non-blank line.")
    parser.add_argument("--json", action="store_true", help="emit JSON with sorted keys")
    parser.add_argument("files", nargs="*", help="files to check; stdin when omitted")
    return parser


def main(argv=None):
    parser = _parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        if code == 0:
            return 0
        return 2
    if not args.files:
        try:
            text = sys.stdin.read()
        except (OSError, UnicodeError) as exc:
            print("error: cannot read stdin: " + str(exc), file=sys.stderr)
            return 2
        result = validate_text(text, "<stdin>")
        if args.json:
            print(json.dumps(result, sort_keys=True))
        elif result["valid"]:
            print("valid: " + str(result["count"]) + " versions")
        else:
            for err in result["errors"]:
                print(str(err["line"]) + ": " + err["type"] + ": " + err["content"] + " (" + err["reason"] + ")", file=sys.stderr)
        return 0 if result["valid"] else 1
    overall_valid = True
    for path in args.files:
        try:
            with open(path, "r", encoding="utf-8") as handle:
                text = handle.read()
        except (OSError, UnicodeError) as exc:
            print("error: cannot read " + path + ": " + str(exc), file=sys.stderr)
            return 2
        result = validate_text(text, path)
        if not result["valid"]:
            overall_valid = False
        if args.json:
            print(json.dumps(result, sort_keys=True))
        elif result["valid"]:
            print(path + ": valid: " + str(result["count"]) + " versions")
        else:
            for err in result["errors"]:
                print(path + ":" + str(err["line"]) + ": " + err["type"] + ": " + err["content"] + " (" + err["reason"] + ")", file=sys.stderr)
    return 0 if overall_valid else 1


if __name__ == "__main__":
    sys.exit(main())
