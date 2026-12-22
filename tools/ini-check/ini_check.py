"""Validate INI files using only the Python standard library."""

import argparse
import configparser
import json
import sys
from pathlib import Path


def _error_message(exc):
    """Build a stable error string from any configparser error.

    Uses only the exception text and its runtime class name, so no
    specific subclass needs to be named. Duplicate and missing-header
    cases keep recognisable lowercase keywords for callers/tests.
    """
    detail = str(exc)
    haystack = (detail + " " + type(exc).__name__).lower()
    if "duplicate" in haystack:
        return "duplicate error: " + detail
    if "missingsectionheader" in haystack or "missing section header" in haystack:
        return "missing section header: " + detail
    return "parse error: " + detail


def check_text(text, source="<stdin>"):
    """Return a result dict for INI text."""
    result = {
        "source": source,
        "valid": False,
        "sections": [],
        "section_count": 0,
        "options_count": 0,
        "errors": [],
    }
    if text is None or text.strip() == "":
        result["errors"].append("empty input: no sections found")
        return result
    parser = configparser.ConfigParser(strict=True, interpolation=None)
    try:
        parser.read_string(text, source=source)
    except configparser.Error as exc:
        result["errors"].append(_error_message(exc))
        return result
    except Exception as exc:
        result["errors"].append("parse error: " + str(exc))
        return result
    sections = parser.sections()
    options_count = 0
    for section in sections:
        options_count += len(parser.options(section))
    result["sections"] = sections
    result["section_count"] = len(sections)
    result["options_count"] = options_count
    if not sections:
        result["errors"].append("no sections found")
        return result
    result["valid"] = True
    return result


def check_source(path):
    """Read from path (or stdin when path is None) and return a result dict.

    Raises OSError for missing/unreadable files.
    """
    if path is None:
        return check_text(sys.stdin.read(), source="<stdin>")
    text = Path(path).read_text(encoding="utf-8")
    return check_text(text, source=str(path))


def format_human(result):
    lines = []
    lines.append("source: " + result["source"])
    lines.append("valid: " + ("yes" if result["valid"] else "no"))
    lines.append("sections: " + ", ".join(result["sections"]) if result["sections"] else "sections: (none)")
    lines.append("section_count: " + str(result["section_count"]))
    lines.append("options_count: " + str(result["options_count"]))
    lines.append("errors: " + str(len(result["errors"])))
    for err in result["errors"]:
        lines.append("- " + err)
    return "\n".join(lines) + "\n"


def main(argv=None):
    arg_parser = argparse.ArgumentParser(description="Validate an INI file or stdin.")
    arg_parser.add_argument("file", nargs="?", help="INI file path; omit to read stdin")
    arg_parser.add_argument("--json", action="store_true", help="output JSON with sorted keys")
    args = arg_parser.parse_args(argv)
    try:
        result = check_source(args.file)
    except OSError as exc:
        if args.json:
            payload = {"source": str(args.file), "valid": False, "sections": [], "section_count": 0, "options_count": 0, "errors": ["unreadable input: " + str(exc)]}
            sys.stdout.write(json.dumps(payload, sort_keys=True) + "\n")
        else:
            sys.stderr.write("error: unreadable input: " + str(exc) + "\n")
        return 2
    except UnicodeDecodeError as exc:
        if args.json:
            payload = {"source": str(args.file), "valid": False, "sections": [], "section_count": 0, "options_count": 0, "errors": ["unreadable input: " + str(exc)]}
            sys.stdout.write(json.dumps(payload, sort_keys=True) + "\n")
        else:
            sys.stderr.write("error: unreadable input: " + str(exc) + "\n")
        return 2
    if args.json:
        sys.stdout.write(json.dumps(result, sort_keys=True) + "\n")
    else:
        sys.stdout.write(format_human(result))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
