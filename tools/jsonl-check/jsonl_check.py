#!/usr/bin/env python3
"""Stdlib-only JSON Lines validator.

Each non-blank line of each input file must be one strict JSON value.
NaN, Infinity and -Infinity are rejected (they are not strict JSON).
Blank lines (empty or whitespace-only) are invalid unless --allow-blank.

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


def validate_text(text, allow_blank=False):
    """Validate a whole document string. Returns (results, summary).

    results: list of {line, ok, blank, error} with 1-based line numbers.
    An empty document has zero lines and is valid.
    A trailing newline does not create an extra blank line (splitlines).
    """
    results = []
    for number, line in enumerate(text.splitlines(), start=1):
        verdict = validate_line(line, allow_blank=allow_blank)
        verdict = dict(verdict)
        verdict = {"line": number, **verdict}
        results.append(verdict)
    summary = {
        "lines": len(results),
        "valid": sum(1 for r in results if r["ok"] and not r["blank"]),
        "blank": sum(1 for r in results if r["blank"]),
        "invalid": sum(1 for r in results if not r["ok"]),
    }
    summary["ok"] = summary["invalid"] == 0
    return results, summary


def validate_file(path, allow_blank=False):
    """Read path as UTF-8 and validate it. Raises OSError/UnicodeDecodeError."""
    with open(path, "r", encoding="utf-8") as handle:
        text = handle.read()
    results, summary = validate_text(text, allow_blank=allow_blank)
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
