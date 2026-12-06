#!/usr/bin/env python3
"""Self-test for ledger_diff.py (stdlib only, no network)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "ledger_diff.py")
sys.path.insert(0, HERE)
import ledger_diff as ld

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


BEFORE = rec("https://same.example", 200, 100) + "\n" + rec("https://gone.example", 200, 50) + "\n" + rec("https://shift.example", 200, 100) + "\n" + rec("https://slow.example", 204, 10) + "\n"
AFTER = rec("https://same.example", 200, 100) + "\n" + rec("https://new.example", 201, 70) + "\n" + rec("https://shift.example", 500, 100) + "\n" + rec("https://slow.example", 204, 99.5) + "\n"
EXPECTED = {"added": ["https://new.example"], "removed": ["https://gone.example"], "changed": [{"url": "https://shift.example", "from": {"status_code": 200, "response_time_ms": 100}, "to": {"status_code": 500, "response_time_ms": 100}}, {"url": "https://slow.example", "from": {"status_code": 204, "response_time_ms": 10}, "to": {"status_code": 204, "response_time_ms": 99.5}}], "unchanged_count": 1}

check("valid diff correct", ld.run_diff(BEFORE, AFTER) == EXPECTED, str(ld.run_diff(BEFORE, AFTER)))
check("identical ledgers all unchanged", ld.run_diff(BEFORE, BEFORE) == {"added": [], "removed": [], "changed": [], "unchanged_count": 4})
check("disjoint ledgers add/remove all", ld.run_diff(rec("https://a.example", 200, 1), rec("https://b.example", 200, 1)) == {"added": ["https://b.example"], "removed": ["https://a.example"], "changed": [], "unchanged_count": 0})
check("added order follows second file", ld.run_diff(rec("https://a.example", 200, 1), rec("https://z.example", 200, 1) + "\n" + rec("https://m.example", 200, 1))["added"] == ["https://z.example", "https://m.example"])
check("removed order follows first file", ld.run_diff(rec("https://z.example", 200, 1) + "\n" + rec("https://m.example", 200, 1), rec("https://a.example", 200, 1))["removed"] == ["https://z.example", "https://m.example"])
check("int vs equal float time unchanged", ld.run_diff(rec("https://a.example", 200, 100), rec("https://a.example", 200, 100.0))["unchanged_count"] == 1)
check("trailing extra data ignored", ld.run_diff(rec("https://a.example", 200, 1) + rec("https://b.example", 200, 1), rec("https://a.example", 200, 1))["unchanged_count"] == 1)
check("boundary codes/times valid", ld.run_diff(rec("https://a.example", 100, 0), rec("https://a.example", 599, 0))["changed"] != [])

bad = [
    ("empty first", "", AFTER),
    ("empty second", BEFORE, "\n"),
    ("duplicate in second", BEFORE, AFTER + rec("https://same.example", 200, 1)),
    ("duplicate in first", BEFORE + rec("https://same.example", 200, 1), AFTER),
    ("bad code in second", BEFORE, rec("https://x.example", 99, 1)),
    ("ftp url in first", rec("ftp://x.example", 200, 1), AFTER),
    ("negative time", BEFORE, rec("https://x.example", 200, -1)),
    ("extra key", BEFORE, json.dumps({"url": "https://x.example", "status_code": 200, "response_time_ms": 1, "extra": 1})),
    ("malformed", "{nope", AFTER),
]
for label, a, b in bad:
    try:
        ld.run_diff(a, b)
        check("rejected: " + label, False)
    except ValueError:
        check("rejected: " + label, True)

with tempfile.TemporaryDirectory() as td:
    pa = os.path.join(td, "before.jsonl"); open(pa, "w").write(BEFORE)
    pb = os.path.join(td, "after.jsonl"); open(pb, "w").write(AFTER)
    pc = os.path.join(td, "bad.jsonl"); open(pc, "w").write(rec("https://x.example", 600, 1))
    pe = os.path.join(td, "empty.jsonl"); open(pe, "w").write("")
    before_files = sorted(os.listdir(td))
    r = run_cli([pa, pb])
    check("CLI valid exits 0", r.returncode == 0, r.stdout + r.stderr)
    try:
        check("CLI valid diff correct", json.loads(r.stdout) == EXPECTED)
    except Exception as exc:
        check("CLI valid output JSON", False, str(exc))
    for label, args in [("bad second", [pa, pc]), ("empty first", [pe, pb]), ("missing", [pa, os.path.join(td, "nope.jsonl")]), ("no args", []), ("one arg", [pa]), ("three args", [pa, pb, pa])]:
        r = run_cli(args)
        check("CLI %s exits 2 empty stdout" % label, r.returncode == 2 and r.stdout == "", repr(r.stdout) + r.stderr)
    r = run_cli([], stdin_text=BEFORE + AFTER)
    check("stdin not read exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli([pa, pb], stdin_text="garbage")
    check("stdin ignored when files given exits 0", r.returncode == 0)
    check("no writes after CLI cases", sorted(os.listdir(td)) == before_files)

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
