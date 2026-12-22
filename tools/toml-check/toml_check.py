"""Validate TOML files or stdin via tomllib. Stdlib only.

Exits: 0 valid, 1 invalid TOML, 2 bad args / missing / unreadable.
"""
import argparse
import io
import json
import re
import sys
import tomllib
from pathlib import Path


def _extract_line_col(message):
    match = re.search(r"line\s+(\d+).*?column\s+(\d+)", message, re.IGNORECASE)
    if match:
        return int(match.group(1)), int(match.group(2))
    match = re.search(r"\(at line\s+(\d+),\s*col\s+(\d+)\)", message)
    if match:
        return int(match.group(1)), int(match.group(2))
    return None, None


def _result_from_data(data):
    keys = sorted(data.keys())
    return {
        "valid": True,
        "top_level_type": "table",
        "top_level_key_count": len(data),
        "top_level_keys": keys,
        "error": None,
        "line": None,
        "column": None,
    }


def _result_from_error(exc):
    message = str(exc)
    line, column = _extract_line_col(message)
    # Newer interpreters may expose line/col attributes directly.
    try:
        attr_line = exc.lineno
    except AttributeError:
        attr_line = None
    try:
        attr_col = exc.colno
    except AttributeError:
        attr_col = None
    if attr_line is not None:
        line = attr_line
    if attr_col is not None:
        column = attr_col
    return {
        "valid": False,
        "top_level_type": None,
        "top_level_key_count": None,
        "top_level_keys": [],
        "error": message,
        "line": line,
        "column": column,
    }


def check_bytes(data):
    """Return (result_dict, exit_code) for raw TOML bytes."""
    try:
        parsed = tomllib.load(io.BytesIO(data))
    except tomllib.TOMLDecodeError as exc:
        return _result_from_error(exc), 1
    except UnicodeDecodeError as exc:
        result = _result_from_error(exc)
        result["error"] = "invalid UTF-8: " + str(exc)
        return result, 1
    return _result_from_data(parsed), 0


def check_text(text):
    return check_bytes(text.encode("utf-8"))


def check_file(path):
    """Return (result_dict, exit_code); unreadable paths give exit 2."""
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        result = {
            "valid": False,
            "top_level_type": None,
            "top_level_key_count": None,
            "top_level_keys": [],
            "error": "unreadable input: " + str(exc),
            "line": None,
            "column": None,
        }
        return result, 2
    result, code = check_bytes(data)
    result["source"] = str(path)
    return result, code


def _read_stdin_bytes():
    try:
        data = sys.stdin.buffer.read()
    except AttributeError:
        text = sys.stdin.read()
        if isinstance(text, str):
            return text.encode("utf-8")
        return text
    if isinstance(data, str):
        return data.encode("utf-8")
    return data


def _print_result(result, as_json):
    if as_json:
        print(json.dumps(result, sort_keys=True, indent=2))
        return
    source = result.get("source", "stdin")
    if result["valid"]:
        print(source + ": valid TOML (top_level_type=table, top_level_key_count=" + str(result["top_level_key_count"]) + ", top_level_keys=" + ", ".join(result["top_level_keys"]) + ")")
    else:
        pos = ""
        if result["line"] is not None:
            pos = " at line " + str(result["line"]) + ", column " + str(result["column"])
        print(source + ": invalid TOML" + pos + ": " + str(result["error"]))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate TOML files or stdin via tomllib.")
    parser.add_argument("files", nargs="*", help="TOML files; if none, read stdin")
    parser.add_argument("--json", action="store_true", help="Emit JSON with sorted keys")
    args = parser.parse_args(argv)
    worst = 0
    if not args.files:
        result, code = check_bytes(_read_stdin_bytes())
        result["source"] = "stdin"
        _print_result(result, args.json)
        return code
    for name in args.files:
        result, code = check_file(name)
        _print_result(result, args.json)
        if code > worst:
            worst = code
    return worst


if __name__ == "__main__":
    sys.exit(main())
