#!/usr/bin/env python3
"""Run a command and record its result as one JSONL record.

Usage:
  python3 run_record.py [--timeout SECONDS] [--output FILE] -- COMMAND [ARGS...]

Prints one JSON object (the record) to stdout. With --output
FILE, also appends the same record as one JSONL line to FILE;
without it nothing is written. Never reads stdin.

Record shape:
  {"command": [str, ...], "returncode": int, "stdout": str,
   "stderr": str, "duration_ms": int, "timed_out": bool,
   "error": str|null}

Exit codes: the command's own returncode when it ran (a signal
death becomes 128+signal), 124 on timeout, 127 when the
command could not be started, 2 on usage/invalid input with
the reason on stderr, nothing on stdout and nothing written.
"""
import json
import os
import subprocess
import sys
import time

DEFAULT_TIMEOUT = 10.0


def validate_timeout(timeout):
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout must be a positive number")
    return float(timeout)


def validate_command(command):
    if not isinstance(command, (list, tuple)) or not command:
        raise ValueError("command must be a non-empty list")
    for item in command:
        if not isinstance(item, str) or not item:
            raise ValueError("command items must be non-empty strings")
    return list(command)


def build_record(command, returncode, stdout, stderr, duration_ms, timed_out, error):
    validate_command(command)
    if isinstance(returncode, bool) or not isinstance(returncode, int):
        raise ValueError("returncode must be an integer")
    if not isinstance(stdout, str) or not isinstance(stderr, str):
        raise ValueError("stdout and stderr must be strings")
    if isinstance(duration_ms, bool) or not isinstance(duration_ms, (int, float)) or duration_ms < 0:
        raise ValueError("duration_ms must be a non-negative number")
    if not isinstance(timed_out, bool):
        raise ValueError("timed_out must be a boolean")
    if error is not None and not isinstance(error, str):
        raise ValueError("error must be a string or null")
    return {
        "command": list(command),
        "returncode": returncode,
        "stdout": stdout,
        "stderr": stderr,
        "duration_ms": int(round(duration_ms)),
        "timed_out": timed_out,
        "error": error,
    }


def _to_text(value):
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def run_command(command, timeout=DEFAULT_TIMEOUT):
    validate_command(command)
    timeout = validate_timeout(timeout)
    start = time.monotonic()
    try:
        proc = subprocess.run(list(command), capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        return build_record(command, 124, _to_text(exc.stdout), _to_text(exc.stderr),
                            (time.monotonic() - start) * 1000, True,
                            "timed out after %s seconds" % timeout)
    except OSError as exc:
        return build_record(command, 127, "", "",
                            (time.monotonic() - start) * 1000, False,
                            str(exc)[:200] or exc.__class__.__name__)
    rc = proc.returncode
    if rc < 0:
        rc = 128 + (-rc)
    return build_record(command, rc, proc.stdout, proc.stderr,
                        (time.monotonic() - start) * 1000, False, None)


def append_record(path, record):
    if not isinstance(path, str) or not path:
        raise ValueError("output path must be a non-empty string")
    line = json.dumps(record, sort_keys=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    return line


def parse_args(argv):
    args = list(argv)
    if "--" not in args:
        raise ValueError("command must follow '--'")
    sep = args.index("--")
    options = args[:sep]
    command = args[sep + 1:]
    timeout = DEFAULT_TIMEOUT
    output = None
    i = 0
    while i < len(options):
        opt = options[i]
        if opt in ("--timeout", "--output"):
            if i + 1 >= len(options):
                raise ValueError(opt + " requires a value")
            val = options[i + 1]
            if opt == "--timeout":
                try:
                    timeout = float(val)
                except ValueError:
                    raise ValueError("--timeout must be a number")
            else:
                output = val
            i += 2
        elif opt.startswith("--timeout=") or opt.startswith("--output="):
            key, _, val = opt[2:].partition("=")
            if key == "timeout":
                try:
                    timeout = float(val)
                except ValueError:
                    raise ValueError("--timeout must be a number")
            else:
                output = val
            i += 1
        else:
            raise ValueError("unknown argument: %r" % opt)
    validate_timeout(timeout)
    validate_command(command)
    if output is not None and (not isinstance(output, str) or not output):
        raise ValueError("--output must be a non-empty path")
    return timeout, output, list(command)


def main(argv):
    try:
        timeout, output, command = parse_args(argv[1:])
    except ValueError as exc:
        print("run_record: " + str(exc), file=sys.stderr)
        return 2
    record = run_command(command, timeout=timeout)
    line = json.dumps(record, sort_keys=True)
    if output is not None:
        try:
            append_record(output, record)
        except OSError as exc:
            print("run_record: cannot write output %r: %s" % (output, exc), file=sys.stderr)
            return 2
    sys.stdout.write(line + "\n")
    return record["returncode"]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
