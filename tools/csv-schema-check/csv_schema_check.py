#!/usr/bin/env python3
"""CSV schema checker (stdlib only, no network).

Validates a CSV file's header against expected columns and checks that
each non-blank row has the same number of fields as the header.

Usage:
    python3 csv_schema_check.py FILE --expected col1,col2,... [options]

Options:
    --json            print one JSON object (sorted keys) instead of text
    --allow-extra     tolerate header columns not in --expected
    --allow-missing   tolerate --expected columns absent from the header
    --strict-order    require the header to equal --expected exactly, in order

Exit codes:
    0  schema and all rows OK
    1  schema mismatch (missing/extra/duplicate/order) or a bad row width
    2  bad arguments, or the file is missing/unreadable/not UTF-8
       (stdout is empty; the error goes to stderr)
"""
import csv
import json
import sys

USAGE = "usage: csv_schema_check.py FILE --expected col1,col2,... [--json] [--allow-extra] [--allow-missing] [--strict-order]"


class UsageError(Exception):
    pass


def parse_expected(raw):
    cols = [c.strip() for c in raw.split(",")]
    if not cols or any(not c for c in cols):
        raise UsageError("--expected must be a non-empty comma-separated list")
    if len(set(cols)) != len(cols):
        raise UsageError("--expected contains duplicate columns")
    return cols


def parse(argv):
    opts = {"json": False, "allow_extra": False, "allow_missing": False,
            "strict_order": False, "expected_raw": None, "file": None}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            raise UsageError(USAGE)
        elif a == "--json":
            opts["json"] = True
        elif a == "--allow-extra":
            opts["allow_extra"] = True
        elif a == "--allow-missing":
            opts["allow_missing"] = True
        elif a == "--strict-order":
            opts["strict_order"] = True
        elif a == "--expected":
            i += 1
            if i >= len(argv):
                raise UsageError("--expected needs a value")
            if opts["expected_raw"] is not None:
                raise UsageError("--expected given twice")
            opts["expected_raw"] = argv[i]
        elif a.startswith("--expected="):
            if opts["expected_raw"] is not None:
                raise UsageError("--expected given twice")
            opts["expected_raw"] = a.split("=", 1)[1]
        elif a.startswith("-"):
            raise UsageError("unknown option: " + a)
        elif opts["file"] is None:
            opts["file"] = a
        else:
            raise UsageError("unexpected argument: " + a)
        i += 1
    if opts["file"] is None:
        raise UsageError("missing FILE")
    if opts["expected_raw"] is None:
        raise UsageError("missing --expected")
    opts["expected"] = parse_expected(opts["expected_raw"])
    del opts["expected_raw"]
    return opts


def check_schema(header, expected, allow_extra=False, allow_missing=False,
                 strict_order=False):
    """Compare header (list of names) against expected; return a result dict.

    header names are compared exactly as given (callers may strip them).
    Missing/extra preserve the order they appear in expected/header.
    """
    seen = set()
    duplicates = []
    for name in header:
        if name in seen and name not in duplicates:
            duplicates.append(name)
        seen.add(name)
    header_set = set(header)
    expected_set = set(expected)
    missing = [c for c in expected if c not in header_set]
    extra = [c for c in header if c not in expected_set]
    order_ok = list(header) == list(expected)
    problems = []
    if duplicates:
        problems.append("duplicate headers: " + ",".join(duplicates))
    if missing and not allow_missing:
        problems.append("missing: " + ",".join(missing))
    if extra and not allow_extra:
        problems.append("extra: " + ",".join(extra))
    if strict_order and not order_ok:
        problems.append("order differs from expected")
    return {"ok": not problems, "header": list(header),
            "expected": list(expected), "missing": missing, "extra": extra,
            "duplicates": duplicates, "order_ok": order_ok,
            "problems": problems}


def check_file(path, expected, allow_extra=False, allow_missing=False,
               strict_order=False):
    """Read path (utf-8-sig) and validate header plus row widths.

    Returns the check_schema dict plus rows_checked and row_errors
    (each {line, fields, expected_fields}; blank lines are skipped).
    Raises OSError / UnicodeDecodeError / csv.Error on unreadable input.
    """
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh)
        try:
            raw_header = next(reader)
        except StopIteration:
            raw_header = None
        header = [c.strip() for c in raw_header] if raw_header is not None else []
        row_errors = []
        rows_checked = 0
        if raw_header is not None:
            width = len(raw_header)
            for line_no, row in enumerate(reader, start=2):
                if not row:
                    continue
                rows_checked += 1
                if len(row) != width:
                    row_errors.append({"line": line_no, "fields": len(row),
                                       "expected_fields": width})
    result = check_schema(header, expected, allow_extra, allow_missing,
                          strict_order)
    if raw_header is None:
        result["ok"] = False
        result["problems"].append("empty file: no header row")
    if row_errors:
        result["ok"] = False
        result["problems"].append(
            "%d row(s) with wrong width" % len(row_errors))
    result["file"] = path
    result["rows_checked"] = rows_checked
    result["row_errors"] = row_errors
    return result


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    try:
        opts = parse(argv)
    except UsageError as exc:
        sys.stderr.write(str(exc) + "\n" + USAGE + "\n")
        return 2
    try:
        result = check_file(opts["file"], opts["expected"],
                            opts["allow_extra"], opts["allow_missing"],
                            opts["strict_order"])
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        sys.stderr.write("error: cannot read %s: %s\n" % (opts["file"], exc))
        return 2
    if opts["json"]:
        sys.stdout.write(json.dumps(result, sort_keys=True) + "\n")
    elif result["ok"]:
        sys.stdout.write("OK: header matches expected columns (%d rows checked)\n"
                         % result["rows_checked"])
    else:
        sys.stdout.write("FAIL: " + "; ".join(result["problems"]) + "\n")
        for err in result["row_errors"]:
            sys.stdout.write("  line %d: %d fields, expected %d\n"
                             % (err["line"], err["fields"], err["expected_fields"]))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
