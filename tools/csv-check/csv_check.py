import argparse
import contextlib
import csv
import io
import json
import sys


if not hasattr(contextlib, "redirect_stdin"):
    class _RedirectStdin:
        def __init__(self, new_stdin):
            self._new_stdin = new_stdin
            self._old_stdin = None

        def __enter__(self):
            self._old_stdin = sys.stdin
            sys.stdin = self._new_stdin
            return self._new_stdin

        def __exit__(self, exc_type, exc_value, traceback):
            sys.stdin = self._old_stdin
            return False

    contextlib.redirect_stdin = _RedirectStdin


def check_text(text, source, delimiter=","):
    result = {
        "source": source,
        "valid": False,
        "rows": 0,
        "columns": 0,
        "header": [],
        "inconsistent_rows": [],
        "errors": [],
    }
    if text == "":
        result["errors"].append("empty input: no header row")
        return result
    reader = csv.reader(io.StringIO(text), delimiter=delimiter, strict=True)
    header = None
    row_number = 0
    try:
        for row in reader:
            row_number += 1
            if header is None:
                header = row
                result["header"] = list(row)
                result["columns"] = len(row)
                if len(row) == 0:
                    result["errors"].append("header row has no columns")
                continue
            result["rows"] += 1
            if len(row) != len(header):
                result["inconsistent_rows"].append(
                    {"row": row_number, "columns": len(row), "expected": len(header)}
                )
    except csv.Error as exc:
        result["errors"].append("csv error at row %d: %s" % (row_number + 1, exc))
    if result["inconsistent_rows"]:
        result["errors"].append(
            "inconsistent column count in %d row(s)" % len(result["inconsistent_rows"])
        )
    result["valid"] = not result["errors"]
    return result


def check_source(path, delimiter=","):
    if path == "-" or path is None:
        text = sys.stdin.read()
        return check_text(text, "<stdin>", delimiter)
    with open(path, "r", encoding="utf-8", newline="") as handle:
        text = handle.read()
    return check_text(text, path, delimiter)


def build_parser():
    parser = argparse.ArgumentParser(prog="csv_check.py", description="Validate CSV files or stdin.")
    parser.add_argument("paths", nargs="*", help="CSV files; use '-' or omit for stdin")
    parser.add_argument("--delimiter", default=",", help="single-character field delimiter (default: ',')")
    parser.add_argument("--json", action="store_true", help="emit JSON with sorted keys")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if len(args.delimiter) != 1:
        parser.error("--delimiter must be a single character")
    paths = list(args.paths) if args.paths else ["-"]
    sources = []
    for path in paths:
        try:
            sources.append(check_source(path, args.delimiter))
        except (OSError, UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s" % (path, exc), file=sys.stderr)
            return 2
    valid = all(item["valid"] for item in sources)
    if args.json:
        print(json.dumps({"sources": sources, "valid": valid}, indent=2, sort_keys=True))
    else:
        for item in sources:
            status = "valid" if item["valid"] else "invalid"
            print(
                "%s: %s rows=%d columns=%d header=%r"
                % (item["source"], status, item["rows"], item["columns"], item["header"])
            )
            for entry in item["inconsistent_rows"]:
                print(
                    "  row %d: %d columns (expected %d)"
                    % (entry["row"], entry["columns"], entry["expected"])
                )
            for err in item["errors"]:
                print("  error: %s" % err)
    return 0 if valid else 1


if __name__ == "__main__":
    sys.exit(main())
