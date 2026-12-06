#!/usr/bin/env python3
"""Self-test for ledger_summary.py (stdlib only, no network)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "ledger_summary.py")
sys.path.insert(0, HERE)
import ledger_summary as led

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


def rec(url, code, ms):
    return json.dumps({"url": url, "status_code": code, "response_time_ms": ms})


GOOD_TEXT = rec("https://example.com", 200, 100) + "\n" + rec("https://example.org", 404, 300) + "\n" + rec("https://example.net", 204, 200) + "\n"
EXPECTED = {"count": 3, "ok_count": 2, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "max_response_time_ms": 300, "urls": ["https://example.com", "https://example.org", "https://example.net"]}

# valid
check("valid summary correct", led.run_ledger(GOOD_TEXT) == EXPECTED, str(led.run_ledger(GOOD_TEXT)))
check("single float time ok", led.run_ledger(rec("https://a.example", 301, 12.5))["mean_response_time_ms"] == 12.5)
check("blank lines ignored", led.run_ledger("\n" + GOOD_TEXT + "\n") == EXPECTED)
check("ok_count excludes 3xx/4xx/5xx", led.run_ledger(rec("https://a.example", 199, 1) + rec("https://b.example", 500, 1))["ok_count"] == 0)
# trailing extra data after first record on a line is ignored (raw_decode)
check("trailing extra data ignored", led.run_ledger(rec("https://example.com", 200, 100) + rec("https://example.org", 404, 300))["count"] == 1)
# duplicate
try:
    led.run_ledger(rec("https://example.com", 200, 1) + "\n" + rec("https://example.com", 500, 2))
    check("duplicate url rejected", False)
except ValueError:
    check("duplicate url rejected", True)
# bad records
bad_cases = [
    ("not json", "{not json"),
    ("array record", "[1,2]"),
    ("missing key", json.dumps({"url": "https://example.com", "status_code": 200})),
    ("extra key", json.dumps({"url": "https://example.com", "status_code": 200, "response_time_ms": 1, "x": 1})),
    ("ftp url", rec("ftp://example.com", 200, 1)),
    ("no host", rec("https://", 200, 1)),
    ("credentials", rec("https://u:p@example.com", 200, 1)),
    ("whitespace url", rec("https://exam ple.com", 200, 1)),
    ("code 99", rec("https://example.com", 99, 1)),
    ("code 600", rec("https://example.com", 600, 1)),
    ("code string", rec("https://example.com", "200", 1)),
    ("code bool", rec("https://example.com", True, 1)),
    ("code float", rec("https://example.com", 200.0, 1)),
    ("negative time", rec("https://example.com", 200, -1)),
    ("time string", rec("https://example.com", 200, "5")),
    ("time bool", rec("https://example.com", 200, True)),
]
for label, text in bad_cases:
    try:
        led.run_ledger(text)
        check("bad rejected: " + label, False, text)
    except ValueError:
        check("bad rejected: " + label, True)
# empty
for label, text in [("empty", ""), ("blanks", "\n  \n")]:
    try:
        led.run_ledger(text)
        check("empty rejected: " + label, False)
    except ValueError:
        check("empty rejected: " + label, True)
# CLI + stdin-not-read + no-writes
with tempfile.TemporaryDirectory() as td:
    good = os.path.join(td, "good.jsonl")
    open(good, "w").write(GOOD_TEXT)
    before = sorted(os.listdir(td))
    r = run_cli([good])
    check("CLI valid exits 0", r.returncode == 0, r.stdout + r.stderr)
    try:
        check("CLI valid summary correct", json.loads(r.stdout) == EXPECTED)
    except Exception as exc:
        check("CLI valid output JSON", False, str(exc))
    check("CLI valid writes nothing", sorted(os.listdir(td)) == before)
    dup = os.path.join(td, "dup.jsonl")
    open(dup, "w").write(rec("https://example.com", 200, 1) + "\n" + rec("https://example.com", 200, 2))
    r = run_cli([dup]); check("CLI duplicate exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    bad = os.path.join(td, "bad.jsonl"); open(bad, "w").write(rec("https://example.com", 99, 1))
    r = run_cli([bad]); check("CLI bad exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    empty = os.path.join(td, "empty.jsonl"); open(empty, "w").write("\n")
    r = run_cli([empty]); check("CLI empty exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([os.path.join(td, "missing.jsonl")]); check("CLI missing exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([]); check("CLI no args exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([good, good]); check("CLI two args exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([], stdin_text=GOOD_TEXT); check("stdin not read: no args + stdin exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli([good], stdin_text="garbage"); check("stdin ignored when file given", r.returncode == 0)
    check("no writes after all CLI cases", sorted(os.listdir(td)) == sorted(before + ["dup.jsonl", "bad.jsonl", "empty.jsonl"]))

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
