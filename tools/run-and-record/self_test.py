#!/usr/bin/env python3
"""Folder-local self-test for run-and-record. No network.

Run alone from this folder: python3 self_test.py
Runs only local sys.executable subprocesses.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_record as rr

fails = []
n = 0


def check(name, cond):
    global n
    n += 1
    if cond:
        print("ok %d. %s" % (n, name))
    else:
        print("FAIL %d. %s" % (n, name))
        fails.append(name)


def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def cli(args, stdin=None):
    return subprocess.run([sys.executable, os.path.join(HERE, "run_record.py")] + args,
                          cwd=HERE, input=stdin, capture_output=True, text=True)


check("validate timeout ok", rr.validate_timeout(5) == 5.0)
check("validate timeout rejects zero", raises(lambda: rr.validate_timeout(0)))
check("validate timeout rejects negative", raises(lambda: rr.validate_timeout(-1)))
check("validate timeout rejects bool", raises(lambda: rr.validate_timeout(True)))
check("validate timeout rejects text", raises(lambda: rr.validate_timeout("5")))
check("validate command rejects empty", raises(lambda: rr.validate_command([])))
check("validate command rejects non-str", raises(lambda: rr.validate_command([1])))
check("validate command rejects empty item", raises(lambda: rr.validate_command([""])))
check("build record", rr.build_record(["x"], 0, "hi\n", "", 12, False, None) == {
    "command": ["x"], "returncode": 0, "stdout": "hi\n", "stderr": "",
    "duration_ms": 12, "timed_out": False, "error": None})
check("build rejects bad returncode", raises(lambda: rr.build_record(["x"], "0", "", "", 1, False, None)))
check("build rejects negative duration", raises(lambda: rr.build_record(["x"], 0, "", "", -1, False, None)))
check("build rejects bad timed_out", raises(lambda: rr.build_record(["x"], 0, "", "", 1, "no", None)))

rec = rr.run_command([sys.executable, "-c", "print('hi')"])
check("run success", rec["returncode"] == 0 and rec["stdout"] == "hi\n" and rec["error"] is None and not rec["timed_out"])
rec = rr.run_command([sys.executable, "-c", "import sys; sys.stderr.write('e'); sys.exit(3)"])
check("run non-zero captured", rec["returncode"] == 3 and rec["stderr"] == "e")
rec = rr.run_command([sys.executable, "-c", "import time; time.sleep(2)"], timeout=0.2)
check("run timeout", rec["timed_out"] is True and rec["returncode"] == 124 and bool(rec["error"]))
rec = rr.run_command(["/nonexistent-run-record-binary-xyz"])
check("run spawn failure", rec["returncode"] == 127 and rec["stdout"] == "" and bool(rec["error"]))
check("run rejects bad timeout", raises(lambda: rr.run_command(["x"], timeout=0)))

check("parse defaults", rr.parse_args(["--", "echo", "hi"]) == (10.0, None, ["echo", "hi"]))
check("parse with options", rr.parse_args(["--timeout", "5", "--output", "f.jsonl", "--", "echo"]) == (5.0, "f.jsonl", ["echo"]))
check("parse equals form", rr.parse_args(["--timeout=2", "--", "echo"])[0] == 2.0)
check("parse rejects missing separator", raises(lambda: rr.parse_args(["echo", "hi"])))
check("parse rejects empty command", raises(lambda: rr.parse_args(["--"])))
check("parse rejects unknown flag", raises(lambda: rr.parse_args(["--nope", "--", "echo"])))
check("parse rejects bad timeout", raises(lambda: rr.parse_args(["--timeout", "0", "--", "echo"])))
check("parse rejects missing value", raises(lambda: rr.parse_args(["--timeout"])))

with tempfile.TemporaryDirectory() as tmp:
    out = os.path.join(tmp, "records.jsonl")
    rr.append_record(out, rr.run_command([sys.executable, "-c", "print(1)"]))
    rr.append_record(out, rr.run_command([sys.executable, "-c", "print(2)"]))
    with open(out, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    check("ledger round-trip", len(lines) == 2 and json.loads(lines[0])["stdout"] == "1\n" and json.loads(lines[1])["stdout"] == "2\n")
    before = set(os.listdir(HERE))
    r = cli(["--", sys.executable, "-c", "print('cli')"])
    check("CLI success prints record", r.returncode == 0 and json.loads(r.stdout)["stdout"] == "cli\n")
    r = cli(["--", sys.executable, "-c", "import sys; sys.exit(4)"])
    check("CLI propagates exit code", r.returncode == 4 and json.loads(r.stdout)["returncode"] == 4)
    r = cli(["echo", "hi"])
    check("CLI usage error exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = cli(["--", "echo"], stdin="https://example.com\n")
    check("CLI stdin not read as command", r.returncode == 0 and json.loads(r.stdout)["command"] == ["echo"])
    check("no writes in tool folder after CLI cases", set(os.listdir(HERE)) == before)

if fails:
    print("FAILED: %s" % ", ".join(fails))
    sys.exit(1)
print("all checks passed")
