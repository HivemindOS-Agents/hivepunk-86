"""Validate UTF-8 in files and stdin text.

Stdlib only. Reports byte length, valid/invalid status, invalid-sequence
offsets/reasons, and a replacement-safe preview. Exit codes: 0 all valid,
1 any invalid UTF-8, 2 bad args / missing / unreadable input.
"""
import argparse
import json
import sys
from pathlib import Path

PREVIEW_LIMIT = 200


def _find_errors(data):
    errors = []
    pos = 0
    while pos < len(data):
        try:
            data[pos:].decode("utf-8")
            break
        except UnicodeDecodeError as exc:
            start = pos + exc.start
            end = pos + exc.end
            if end <= start:
                end = start + 1
            errors.append({"offset": start, "end": end, "reason": exc.reason or "invalid UTF-8"})
            pos = end
    return errors


def validate_bytes(data, source="<bytes>"):
    """Return a result dict for raw bytes."""
    errors = _find_errors(data)
    text = data.decode("utf-8", errors="replace")
    if len(text) > PREVIEW_LIMIT:
        text = text[:PREVIEW_LIMIT] + "..."
    return {
        "source": source,
        "bytes": len(data),
        "valid": not errors,
        "invalid_sequences": len(errors),
        "errors": errors,
        "preview": text,
    }


def validate_file(path):
    """Return a result dict for a file path. Raises OSError if unreadable."""
    data = Path(path).read_bytes()
    return validate_bytes(data, source=str(path))


def _read_stdin():
    return sys.stdin.buffer.read()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="utf8_check.py", description="Validate UTF-8 in files or stdin.")
    parser.add_argument("files", nargs="*", help="Files to check; '-' means stdin. With no files, stdin is read.")
    parser.add_argument("--json", action="store_true", help="Emit JSON with sorted keys.")
    parser.add_argument("--stdin", action="store_true", help="Read stdin even if files are given.")
    args = parser.parse_args(argv)
    sources = list(args.files)
    if args.stdin or not sources:
        sources = sources + ["-"] if args.stdin else ["-"]
    results = []
    had_io_error = False
    saw_invalid = False
    for source in sources:
        if source == "-":
            try:
                data = _read_stdin()
            except OSError as exc:
                print(f"utf8_check: cannot read stdin: {exc}", file=sys.stderr)
                had_io_error = True
                continue
            results.append(validate_bytes(data, source="<stdin>"))
        else:
            try:
                results.append(validate_file(source))
            except OSError as exc:
                print(f"utf8_check: {source}: {exc}", file=sys.stderr)
                had_io_error = True
    for item in results:
        if not item["valid"]:
            saw_invalid = True
    if args.json:
        print(json.dumps({"results": results}, sort_keys=True, ensure_ascii=False))
    else:
        for item in results:
            status = "valid" if item["valid"] else "invalid"
            print(f"{item['source']}: {status} bytes={item['bytes']} invalid_sequences={item['invalid_sequences']}")
            for err in item["errors"]:
                print(f"  offset={err['offset']} end={err['end']} reason={err['reason']}")
    if had_io_error:
        return 2
    return 1 if saw_invalid else 0


if __name__ == "__main__":
    raise SystemExit(main())
