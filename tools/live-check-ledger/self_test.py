#!/usr/bin/env python3
"""Self-test for ledger_summary.py and merge_ledgers.py (stdlib only, no network)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "ledger_summary.py")
MERGE = os.path.join(HERE, "merge_ledgers.py")
sys.path.insert(0, HERE)
import ledger_summary as led
import merge_ledgers as mg

failures = []
count = [0]


def check(label, cond, extra=""):
    count[0] += 1
    if cond:
        print("ok %3d. %s" % (count[0], label))
    else:
        failures.append(label)
        print("FAIL %d. %s %s" % (count[0], label, extra))


def run_cli(script, args, stdin_text=""):
    return subprocess.run([sys.executable, script] + args, input=stdin_text, capture_output=True, text=True, cwd=HERE)


def rec(url, code, ms):
    return json.dumps({"url": url, "status_code": code, "response_time_ms": ms})


GOOD_TEXT = rec("https://example.com", 200, 100) + "\n" + rec("https://example.org", 404, 300) + "\n" + rec("https://example.net", 204, 200) + "\n"
EXPECTED = {"count": 3, "ok_count": 2, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "max_response_time_ms": 300, "urls": ["https://example.com", "https://example.org", "https://example.net"]}

check("valid summary correct", led.run_ledger(GOOD_TEXT) == EXPECTED, str(led.run_ledger(GOOD_TEXT)))
check("trailing extra data ignored", led.run_ledger(rec("https://example.com", 200, 100) + rec("https://example.org", 404, 300))["count"] == 1)
try:
    led.run_ledger(rec("https://example.com", 200, 1) + "\n" + rec("https://example.com", 500, 2))
    check("duplicate url rejected", False)
except ValueError:
    check("duplicate url rejected", True)
for label, text in [("bad code", rec("https://example.com", 99, 1)), ("empty", ""), ("ftp url", rec("ftp://example.com", 200, 1))]:
    try:
        led.run_ledger(text)
        check("rejected: " + label, False)
    except ValueError:
        check("rejected: " + label, True)

# merge: pure functions
A = rec("https://a.example", 200, 100) + "\n" + rec("https://b.example", 500, 300) + "\n"
B = rec("https://c.example", 204, 200) + "\n"
MERGED = {"count": 3, "ok_count": 2, "by_status": {"200": 1, "204": 1, "500": 1}, "mean_response_time_ms": 200.0, "max_response_time_ms": 300, "urls": ["https://a.example", "https://b.example", "https://c.example"]}
check("merge summary correct", mg.run_merge([A, B]) == MERGED, str(mg.run_merge([A, B])))
check("merge order follows argument order", mg.run_merge([B, A])["urls"][0] == "https://c.example")
check("merge three files", mg.run_merge([A, B, rec("https://d.example", 301, 50)])["count"] == 4)
for label, texts in [("cross-file duplicate", [A, rec("https://a.example", 200, 1)]), ("empty file", [A, "\n"]), ("bad record in second", [A, rec("https://z.example", 99, 1)]), ("no texts", [])]:
    try:
        mg.run_merge(texts)
        check("merge rejected: " + label, False)
    except ValueError:
        check("merge rejected: " + label, True)

# CLI: ledger_summary + merge, no writes, stdin ignored
with tempfile.TemporaryDirectory() as td:
    pa = os.path.join(td, "a.jsonl"); open(pa, "w").write(A)
    pb = os.path.join(td, "b.jsonl"); open(pb, "w").write(B)
    pc = os.path.join(td, "c.jsonl"); open(pc, "w").write(rec("https://a.example", 200, 1))
    pe = os.path.join(td, "empty.jsonl"); open(pe, "w").write("\n")
    before = sorted(os.listdir(td))
    r = run_cli(CLI, [pa]); check("ledger CLI valid exits 0", r.returncode == 0)
    r = run_cli(MERGE, [pa, pb])
    check("merge CLI valid exits 0", r.returncode == 0, r.stdout + r.stderr)
    try:
        check("merge CLI summary correct", json.loads(r.stdout) == MERGED)
    except Exception as exc:
        check("merge CLI output JSON", False, str(exc))
    r = run_cli(MERGE, [pa, pc]); check("merge CLI cross-duplicate exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli(MERGE, [pa, pe]); check("merge CLI empty file exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli(MERGE, [pa]); check("merge CLI single file exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli(MERGE, []); check("merge CLI no args exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli(MERGE, [pa, os.path.join(td, "missing.jsonl")]); check("merge CLI missing exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli(MERGE, [], stdin_text=A + B); check("merge stdin not read exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli(MERGE, [pa, pb], stdin_text="garbage"); check("merge stdin ignored when files given", r.returncode == 0)
    check("no writes after CLI cases", sorted(os.listdir(td)) == before)

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
