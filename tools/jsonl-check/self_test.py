#!/usr/bin/env python3
"""Self-test for jsonl_check. Run with no arguments, no network.

Blocks all sockets, builds fixtures at run time in a temp dir inside
this folder, exercises the library and the CLI (including --json and
exit codes 0/1/2), prints a summary, and exits 0 only if all pass.
"""
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def block_sockets():
    def _blocked(*args, **kwargs):
        raise RuntimeError("network access is blocked in self-test")
    socket.socket = _blocked
    socket.create_connection = _blocked
    socket.getaddrinfo = _blocked


block_sockets()

import jsonl_check  # noqa: E402

CHECKS = []


def check(name, condition, detail=""):
    CHECKS.append((name, bool(condition), detail))


def cli(args):
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, "jsonl_check.py")] + args,
        capture_output=True, text=True, cwd=HERE,
    )
    return proc.returncode, proc.stdout, proc.stderr


def run_tests(tmp):
    # Library: validate_text
    results, summary = jsonl_check.validate_text('{"a": 1}\n[1, 2]\n"x"\n42\n')
    check("lib all valid", summary == {"lines": 4, "valid": 4, "blank": 0, "invalid": 0, "ok": True}, repr(summary))
    check("lib line numbers", [r["line"] for r in results] == [1, 2, 3, 4])
    results, summary = jsonl_check.validate_text('{"a": 1}\nnot json\n')
    check("lib one invalid", summary["invalid"] == 1 and summary["ok"] is False, repr(summary))
    check("lib invalid line no", results[1]["line"] == 2 and results[1]["error"], repr(results))
    results, summary = jsonl_check.validate_text("")
    check("lib empty doc valid", summary["lines"] == 0 and summary["ok"] is True, repr(summary))
    results, summary = jsonl_check.validate_text('{"a": 1}\n\n')
    check("lib trailing newline no extra line", summary["lines"] == 1 and summary["ok"] is True, repr(summary))
    results, summary = jsonl_check.validate_text('{"a": 1}\n\n{"b": 2}\n')
    check("lib blank line invalid by default", summary["blank"] == 1 and summary["invalid"] == 1 and summary["ok"] is False, repr(summary))
    results, summary = jsonl_check.validate_text('{"a": 1}\n   \n{"b": 2}\n', allow_blank=True)
    check("lib blank allowed", summary["blank"] == 1 and summary["invalid"] == 0 and summary["ok"] is True, repr(summary))
    results, summary = jsonl_check.validate_text("NaN\nInfinity\n")
    check("lib non-strict constants rejected", summary["invalid"] == 2, repr(summary))
    results, summary = jsonl_check.validate_text('{"a": 1} extra\n')
    check("lib trailing junk rejected", summary["invalid"] == 1, repr(summary))
    # Library: validate_line
    check("line scalar valid", jsonl_check.validate_line("true")["ok"] is True)
    check("line blank verdict", jsonl_check.validate_line("  ") == {"ok": False, "blank": True, "error": "blank line"})
    # Library: parse
    check("parse ok", jsonl_check.parse(["--json", "--allow-blank", "a.jsonl"]) == (True, True, ["a.jsonl"]))
    for bad in ([], ["--bogus"], ["--json"]):
        try:
            jsonl_check.parse(bad)
            check("parse rejects " + repr(bad), False)
        except ValueError:
            check("parse rejects " + repr(bad), True)
    # Fixtures on disk
    good = os.path.join(tmp, "good.jsonl")
    bad = os.path.join(tmp, "bad.jsonl")
    blanky = os.path.join(tmp, "blanky.jsonl")
    with open(good, "w", encoding="utf-8") as fh:
        fh.write('{"a": 1}\n[2, 3]\n"ok"\n')
    with open(bad, "w", encoding="utf-8") as fh:
        fh.write('{"a": 1}\n{oops}\n')
    with open(blanky, "w", encoding="utf-8") as fh:
        fh.write('{"a": 1}\n\n')
    nonutf8 = os.path.join(tmp, "nonutf8.jsonl")
    with open(nonutf8, "wb") as fh:
        fh.write(b"{\xff}\n")
    # Library: validate_file
    entry = jsonl_check.validate_file(good)
    check("file good", entry["ok"] is True and entry["valid"] == 3, repr(entry))
    entry = jsonl_check.validate_file(bad)
    check("file bad", entry["ok"] is False and entry["invalid"] == 1, repr(entry))
    # CLI: exit 0 / 1 / 2
    rc, out, err = cli([good])
    check("cli good exit0", rc == 0 and "OK" in out and err == "", repr((rc, out, err)))
    rc, out, err = cli([bad])
    check("cli bad exit1", rc == 1 and "INVALID" in out and ":2:" in out, repr((rc, out, err)))
    rc, out, err = cli([blanky])
    check("cli blank exit1 default", rc == 1, repr((rc, out, err)))
    rc, out, err = cli(["--allow-blank", blanky])
    check("cli blank exit0 allowed", rc == 0, repr((rc, out, err)))
    rc, out, err = cli([good, bad])
    check("cli mixed exit1", rc == 1 and out.count(":") >= 2, repr((rc, out, err)))
    rc, out, err = cli([os.path.join(tmp, "missing.jsonl")])
    check("cli missing exit2", rc == 2 and out == "" and err != "", repr((rc, out, err)))
    rc, out, err = cli([nonutf8])
    check("cli non-utf8 exit2", rc == 2 and out == "" and "UTF-8" in err, repr((rc, out, err)))
    rc, out, err = cli([])
    check("cli no args exit2", rc == 2 and out == "" and err != "", repr((rc, out, err)))
    rc, out, err = cli(["--bogus", good])
    check("cli bad flag exit2", rc == 2 and out == "", repr((rc, out, err)))
    rc, out, err = cli([tmp])
    check("cli directory exit2", rc == 2 and out == "", repr((rc, out, err)))
    # CLI: --json
    rc, out, err = cli(["--json", good, bad])
    payload = json.loads(out) if rc == 1 else {}
    check("cli json exit1 shape", rc == 1 and payload.get("ok") is False and len(payload.get("files", [])) == 2, repr((rc, out, err)))
    check("cli json one line", out.count("\n") == 1 and out.endswith("\n"), repr(out))
    if payload.get("files"):
        check("cli json bad detail", payload["files"][1]["lines_detail"][1]["line"] == 2, repr(payload))
    rc, out, err = cli(["--json", good])
    payload = json.loads(out) if rc == 0 else {}
    check("cli json exit0 ok", rc == 0 and payload.get("ok") is True, repr((rc, out, err)))
    # main() with injected streams
    stream = io.StringIO()
    rc = jsonl_check.main([good], stdout=stream, stderr=io.StringIO())
    check("main returns 0", rc == 0 and "OK" in stream.getvalue(), repr(rc))


def main():
    tmp = tempfile.mkdtemp(prefix="jsonl-check-test-", dir=HERE)
    try:
        run_tests(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [c for c in CHECKS if not c[1]]
    for name, ok, detail in CHECKS:
        print(("PASS " if ok else "FAIL ") + name + ((" :: " + detail) if (detail and not ok) else ""))
    print("%d/%d checks passed" % (len(CHECKS) - len(failed), len(CHECKS)))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
