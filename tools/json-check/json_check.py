"""Validate JSON from files or stdin (stdlib only).

Reports, per input: validity, top-level kind, Python type, and the
parse-error position (line, column, offset) when invalid.

Usage:
    python3 json_check.py [--json] [FILE ...]

If no FILE is given, JSON is read from stdin.
Exit codes: 0 = all valid, 1 = any invalid,
2 = bad arguments or missing/unreadable input.
"""

import argparse
import json
import sys
from pathlib import Path


def python_type_name(value):
    """Return the JSON-style Python type name for a decoded value."""
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, dict):
        return "dict"
    if isinstance(value, list):
        return "list"
    if isinstance(value, str):
        return "str"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if value is None:
        return "NoneType"
    return type(value).__name__


def top_level_kind(value):
    """Return the JSON top-level kind for a decoded value."""
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (int, float)):
        return "number"
    if value is None:
        return "null"
    return "unknown"


def _result(source, valid, status, kind, py_type, char_count, error):
    return {
        "source": source,
        "status": status,
        "valid": valid,
        "top_level_kind": kind,
        "python_type": py_type,
        "char_count": char_count,
        "error": error,
    }


def validate_text(text, source="<stdin>"):
    """Validate one JSON text and return a result dict.

    ``error`` is None when valid, otherwise a dict with ``kind``,
    ``message``, ``line``, ``column`` and ``pos`` (character offset).
    """
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        error = {
            "kind": "parse_error",
            "message": exc.msg,
            "line": exc.lineno,
            "column": exc.colno,
            "pos": exc.pos,
        }
        return _result(source, False, "invalid", "invalid", None,
                       len(text), error)
    return _result(source, True, "valid", top_level_kind(value),
                   python_type_name(value), len(text), None)


def check_path(path_text):
    """Validate one file path; return (result, exit_contribution)."""
    path = Path(path_text)
    try:
        raw = path.read_bytes()
    except FileNotFoundError as exc:
        error = {"kind": "missing", "message": str(exc),
                 "line": None, "column": None, "pos": None}
        return _result(path_text, False, "missing", None, None, 0,
                       error), 2
    except OSError as exc:
        error = {"kind": "unreadable", "message": str(exc),
                 "line": None, "column": None, "pos": None}
        return _result(path_text, False, "unreadable", None, None, 0,
                       error), 2
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        error = {"kind": "parse_error",
                 "message": "invalid UTF-8: " + exc.reason,
                 "line": None, "column": None, "pos": exc.start}
        return _result(path_text, False, "invalid", "invalid", None,
                       len(raw), error), 1
    result = validate_text(text, source=path_text)
    return result, (0 if result["valid"] else 1)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="json_check.py",
        description="Validate JSON files or stdin.")
    parser.add_argument("--json", action="store_true",
                        dest="json_output",
                        help="print one JSON object with sorted keys")
    parser.add_argument("files", nargs="*", metavar="FILE",
                        help="JSON files (default: read stdin)")
    return parser


def _print_human(result):
    if result["valid"]:
        print(result["source"] + ": valid (" + result["top_level_kind"]
              + ", " + result["python_type"] + ")")
    elif result["status"] == "invalid":
        err = result["error"]
        if err["line"] is not None:
            print(result["source"] + ": invalid at line "
                  + str(err["line"]) + " column " + str(err["column"])
                  + " (pos " + str(err["pos"]) + "): " + err["message"])
        else:
            print(result["source"] + ": invalid at pos "
                  + str(err["pos"]) + ": " + err["message"])
    else:
        print(result["source"] + ": " + result["status"] + ": "
              + result["error"]["message"])


def main(argv=None):
    """Run the CLI; return 0 (valid), 1 (invalid) or 2 (bad/missing)."""
    args = build_parser().parse_args(argv)
    results = []
    code = 0
    if args.files:
        for path_text in args.files:
            result, contribution = check_path(path_text)
            results.append(result)
            if contribution == 2:
                code = 2
            elif contribution == 1 and code != 2:
                code = 1
    else:
        result = validate_text(sys.stdin.read(), source="<stdin>")
        results.append(result)
        code = 0 if result["valid"] else 1
    if args.json_output:
        payload = {
            "count": len(results),
            "valid": all(item["valid"] for item in results),
            "exit_code": code,
            "results": results,
        }
        print(json.dumps(payload, sort_keys=True, indent=2))
    else:
        for result in results:
            _print_human(result)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
