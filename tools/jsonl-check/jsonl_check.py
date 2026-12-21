#!/usr/bin/env python3
"""Stdlib-only JSON Lines validator.

Each non-blank line of each input file must be one strict JSON value.
NaN, Infinity and -Infinity are rejected (they are not strict JSON).
Blank lines (empty or whitespace-only) are invalid unless --allow-blank.

Lines are separated by "\n" only (a trailing "\r" is stripped, so CRLF
files work).

validate_text() is lenient about trailing blank lines: trailing empty
segments after the final newline are stripped before validation, so a
document ending in blank lines validates as if they were not there.
validate_file() is strict: it validates the lines exactly as split,
so genuine blank lines anywhere, including at the end of a file, are
counted. This keeps the CLI blank-file check (exit 1) intact while
validate_text('{"a": 1}\n\n') reports lines=1, ok=True.

Usage: python3 jsonl_check.py [--json] [--allow-blank] FILE [FILE ...]

Exit codes:
  0  every line of every file is valid
  1  at least one line is invalid
  2  bad arguments, or a missing / unreadable / non-UTF-8 file
     (message on stderr, nothing on stdout)

--json prints one line of JSON (sorted keys) describing every file and
line verdict. Without --json it prints a short human-readable summary.
"""
import json
import sys


def _reject_constant(name):
    raise ValueError("invalid JSON constant: " + name)


def split_lines(text):
    """Split text into lines on "\\n" only.

    Exactly one terminating newline is not an extra line: the empty
    segment after the final "\\n" is dropped. An empty text has no lines.
    A trailing "\\r" on a line (CRLF) is removed. Other Unicode line
    separators (U+2028, \\x0b, \\x0c, ...) do not split lines.
    """
    parts = text.split("\n")
    if parts and parts[-1] == "":
        parts.pop()
    return [p[:-1] if p.endswith("\r") else p for p in parts]


def _strip_trailing_blank(lines):
    """Drop trailing blank (empty/whitespace-only) segments."""
    result = list(lines)
    while result and result[-1].strip() == "":
        result.pop()
    return result


def validate_line(line, allow_blank=False):
    """Return a dict verdict for one line (without trailing newline)."""
    if line.strip() == "":
        if allow_blank:
            return {"ok": True, "blank": True, "error": None}
        return {"ok": False, "blank": True, "error": "blank line"}
    try:
        json.loads(line, parse_constant=_reject_constant)
    except ValueError as exc:
        return {"ok": False, "blank": False, "error": str(exc)}
    return {"ok": True, "blank": False, "error": None}


def _validate_lines(lines, allow_blank=False):
    results = []
    for number, line in enumerate(lines, start=1):
        verdict = validate_line(line, allow_blank=allow_blank)
        results.append({"line": number, **verdict})
    summary = {
        "lines": len(results),
        "valid": sum(1 for r in results if r["ok"] and not r["blank"]),
        "blank": sum(1 for r in results if r["blank"]),
        "invalid": sum(1 for r in results if not r["ok"]),
    }
    summary["ok"] = summary["invalid"] == 0
    return results, summary


def validate_text(text, allow_blank=False):
    """Validate a whole document string. Returns (results, summary).

    Trailing blank lines after the final newline are not counted as
    lines: trailing empty segments are stripped before validation.
    Blank lines in the middle are still counted. An empty document
    has zero lines and is valid.
    """
    lines = _strip_trailing_blank(split_lines(text))
    return _validate_lines(lines, allow_blank=allow_blank)


def validate_file(path, allow_blank=False):
    """Read path as UTF-8 and validate it. Raises OSError/UnicodeDecodeError.

    Unlike validate_text, no trailing segments are stripped: genuine
    blank lines at the end of a file are counted, so a file containing
    '{"a": 1}\\n\\n' is invalid (exit 1 via the CLI) by default.
    """
    with open(path, "r", encoding="utf-8", newline="") as handle:
        text = handle.read()
    lines = split_lines(text)
    results, summary = _validate_lines(lines, allow_blank=allow_blank)
    entry = {"file": path, **summary, "lines_detail": results}
    return entry


def parse(argv):
    """Parse arguments. Raises ValueError on bad arguments."""
    as_json = False
    allow_blank = False
    files = []
    for arg in argv:
        if arg == "--json":
            as_json = True
        elif arg == "--allow-blank":
            allow_blank = True
        elif arg.startswith("-") and arg != "-":
            raise ValueError("unknown argument: " + arg)
        else:
            files.append(arg)
    if not files:
        raise ValueError("at least one FILE is required")
    return as_json, allow_blank, files


def format_text(entries):
    out = []
    for entry in entries:
        state = "OK" if entry["ok"] else "INVALID"
        out.append(
            "%s: %s (%d lines, %d valid, %d blank, %d invalid)"
            % (entry["file"], state, entry["lines"], entry["valid"], entry["blank"], entry["invalid"])
        )
        for r in entry["lines_detail"]:
            if not r["ok"]:
                out.append("%s:%d: invalid JSON: %s" % (entry["file"], r["line"], r["error"]))
    return "\n".join(out) + ("\n" if out else "")


def format_json(entries):
    payload = {"ok": all(e["ok"] for e in entries), "files": entries}
    return json.dumps(payload, sort_keys=True, ensure_ascii=False) + "\n"


def main(argv=None, stdout=None, stderr=None):
    stdout = sys.stdout if stdout is None else stdout
    stderr = sys.stderr if stderr is None else stderr
    try:
        as_json, allow_blank, files = parse(list(sys.argv[1:] if argv is None else argv))
    except ValueError as exc:
        stderr.write("error: %s\n" % exc)
        return 2
    entries = []
    for path in files:
        try:
            entries.append(validate_file(path, allow_blank=allow_blank))
        except UnicodeDecodeError as exc:
            stderr.write("error: %s: not valid UTF-8 (%s)\n" % (path, exc))
            return 2
        except OSError as exc:
            stderr.write("error: %s: %s\n" % (path, exc.strerror or exc))
            return 2
    if as_json:
        stdout.write(format_json(entries))
    else:
        stdout.write(format_text(entries))
    return 0 if all(e["ok"] for e in entries) else 1


if __name__ == "__main__":
    sys.exit(main())
