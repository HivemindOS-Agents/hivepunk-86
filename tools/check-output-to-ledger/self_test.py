#!/usr/bin/env python3
"""Self-test for check_output.py (stdlib only, no network)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "check_output.py")
sys.path.insert(0, HERE)
import check_output as co

failures = []
count = [0]


def check(label, cond, extra=""):
    count[0] += 1
    if cond:
        print("ok %3d. %s" % (count[0], label))
    else:
        failures.append(label)
        print("FAIL %d. %s %s" % (count[0], label, extra))


def run_cli(args, stdin_text=""):
    return subprocess.run([sys.executable, CLI] + args, input=stdin_text, capture_output=True, text=True, cwd=HERE)


def payload(url, code, ms, ok=True):
    return json.dumps({"ok": ok, "tool": "website_status_check", "data": {"url": url, "final_url": url, "status_code": code, "response_time_ms": ms, "tls_present": True, "extra_ignored": "x"}, "meta": {"format": "x402/v1"}})


GOOD = payload("https://github.com/HivemindOS-Agents/hivepunk-86/tree/main/tools/manifest-pipeline", 200, 880)
EXPECTED_REC = {"url": "https://github.com/HivemindOS-Agents/hivepunk-86/tree/main/tools/manifest-pipeline", "status_code": 200, "response_time_ms": 880}

check("valid converts to expected record", co.convert_text(GOOD) == EXPECTED_REC, str(co.convert_text(GOOD)))
check("valid line is one JSON object", json.loads(co.run_convert(GOOD)) == EXPECTED_REC)
check("float time allowed", co.convert_text(payload("https://example.com", 204, 12.5))["response_time_ms"] == 12.5)
check("zero time allowed", co.convert_text(payload("https://example.com", 200, 0))["response_time_ms"] == 0)
check("boundary code 599 allowed", co.convert_text(payload("https://example.com", 599, 1))["status_code"] == 599)
check("boundary code 100 allowed", co.convert_text(payload("https://example.com", 100, 1))["status_code"] == 100)

bad_cases = [
    ("empty", ""),
    ("blank", "  \n"),
    ("malformed", "{not json"),
    ("not object", "[1,2]"),
    ("ok false", payload("https://example.com", 200, 1, ok=False)),
    ("ok missing", json.dumps({"data": {"url": "https://example.com", "status_code": 200, "response_time_ms": 1}})),
    ("data missing", json.dumps({"ok": True})),
    ("data not object", json.dumps({"ok": True, "data": []})),
    ("url missing", json.dumps({"ok": True, "data": {"status_code": 200, "response_time_ms": 1}})),
    ("ftp url", payload("ftp://example.com", 200, 1)),
    ("no host", payload("https://", 200, 1)),
    ("credentials", payload("https://user:pw@example.com", 200, 1)),
    ("whitespace url", payload("https://exa mple.com", 200, 1)),
    ("code too low", payload("https://example.com", 99, 1)),
    ("code too high", payload("https://example.com", 600, 1)),
    ("code float", payload("https://example.com", 200.0, 1)),
    ("code bool", json.dumps({"ok": True, "data": {"url": "https://example.com", "status_code": True, "response_time_ms": 1}})),
    ("code string", payload("https://example.com", "200", 1)),
    ("negative time", payload("https://example.com", 200, -1)),
    ("string time", payload("https://example.com", 200, "12")),
    ("bool time", json.dumps({"ok": True, "data": {"url": "https://example.com", "status_code": 200, "response_time_ms": False}})),
    ("infinite time", json.dumps({"ok": True, "data": {"url": "https://example.com", "status_code": 200, "response_time_ms": float("inf")}})),
]
for label, text in bad_cases:
    try:
        co.convert_text(text)
        check("rejected: " + label, False)
    except ValueError:
        check("rejected: " + label, True)

# CLI: valid, bad, missing, stdin, no writes
with tempfile.TemporaryDirectory() as td:
    good = os.path.join(td, "good.json"); open(good, "w").write(GOOD)
    bad = os.path.join(td, "bad.json"); open(bad, "w").write(payload("https://example.com", 99, 1))
    empty = os.path.join(td, "empty.json"); open(empty, "w").write("")
    before = sorted(os.listdir(td))
    r = run_cli([good])
    check("CLI valid exits 0", r.returncode == 0, r.stdout + r.stderr)
    try:
        check("CLI valid one line expected record", r.stdout.count("\n") == 1 and json.loads(r.stdout) == EXPECTED_REC, repr(r.stdout))
    except Exception as exc:
        check("CLI valid output parseable", False, str(exc))
    for label, args in [("bad file", [bad]), ("empty file", [empty]), ("missing", [os.path.join(td, "nope.json")]), ("no args", []), ("two args", [good, good])]:
        r = run_cli(args)
        check("CLI %s exits 2 empty stdout" % label, r.returncode == 2 and r.stdout == "", repr(r.stdout) + r.stderr)
    r = run_cli([], stdin_text=GOOD)
    check("stdin not read exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli([good], stdin_text="garbage")
    check("stdin ignored when file given exits 0", r.returncode == 0 and json.loads(r.stdout) == EXPECTED_REC)
    check("no writes after CLI cases", sorted(os.listdir(td)) == before)

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
