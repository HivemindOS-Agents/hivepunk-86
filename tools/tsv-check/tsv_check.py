"""Validate TSV files or stdin (stdlib only).

Semantics:
- Fields are split on tab only; quoting is not special, so a tab
  inside quotes still separates fields and quotes are kept literally.
- The first non-blank row sets the expected column count; every
  later non-blank row must have the same number of fields.
- A blank line (an empty line) is an error. A final newline alone
  is not a blank line; a trailing empty line is.
- Empty input (no lines at all) is invalid.
- Empty fields (adjacent tabs, leading/trailing tab) are allowed
  as long as the field count is consistent.

Exit codes: 0 valid, 1 invalid, 2 bad args / missing / unreadable.
"""

import argparse
import json
import sys


def validate_text(text, source="stdin"):
    """Validate TSV text and return a result dict."""
    errors = []
    lines = text.splitlines()
    if not lines:
        errors.append({"line": 0, "message": "empty input: no rows"})
    columns = None
    rows = 0
    for number, line in enumerate(lines, 1):
        if line == "":
            errors.append({"line": number, "message": "blank line"})
            continue
        rows += 1
        count = len(line.split("\t"))
        if columns is None:
            columns = count
        elif count != columns:
            errors.append(
                {
                    "line": number,
                    "message": "expected %d columns, found %d" % (columns, count),
                }
            )
    return {
        "columns": columns if columns is not None else 0,
        "errors": errors,
        "ok": not errors,
        "rows": rows,
        "source": source,
    }


def _parser():
    parser = argparse.ArgumentParser(
        prog="tsv_check.py",
        description="Validate TSV files or stdin.",
    )
    parser.add_argument("file", nargs="?", help="TSV file to check (default: stdin)")
    parser.add_argument("--json", action="store_true", help="emit JSON with sorted keys")
    return parser


def main(argv=None):
    try:
        args = _parser().parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        if isinstance(code, int):
            return code
        return 0 if code is None else 2
    if args.file is not None:
        try:
            with open(args.file, "r", encoding="utf-8") as handle:
                text = handle.read()
        except (OSError, UnicodeError) as exc:
            print("error: cannot read %s: %s" % (args.file, exc), file=sys.stderr)
            return 2
        source = args.file
    else:
        try:
            text = sys.stdin.read()
        except (OSError, UnicodeError) as exc:
            print("error: cannot read stdin: %s" % exc, file=sys.stderr)
            return 2
        source = "stdin"
    result = validate_text(text, source=source)
    if args.json:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        if result["ok"]:
            # Human summary counts data rows, excluding the header row.
            print(
                "OK: %s: %d rows, %d columns"
                % (source, result["rows"] - 1, result["columns"])
            )
        else:
            print(
                "INVALID: %s: %d error(s)" % (source, len(result["errors"]))
            )
            for error in result["errors"]:
                print("line %d: %s" % (error["line"], error["message"]))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
