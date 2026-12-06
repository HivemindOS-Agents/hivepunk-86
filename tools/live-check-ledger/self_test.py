#!/usr/bin/env python3
"""Self-test for live-check-ledger tools (stdlib only, no network)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ledger_summary as led
import merge_ledgers as mg
import filter_ledgers as fl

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
    return subprocess.run([sys.executable, os.path.join(HERE, script)] + args, input=stdin_text, capture_output=True, text=True, cwd=HERE)


def rec(url, code, ms):
    return json.dumps({"url": url, "status_code": code, "response_time_ms": ms})


LEDGER = rec("https://a.example", 200, 100) + "\n" + rec("https://b.example", 404, 300) + "\n" + rec("https://c.example", 204, 200) + "\n"
OTHER = rec("https://d.example", 500, 50) + "\n"

# ledger_summary
check("summary valid", led.summarize(led.parse_ledger_text(LEDGER)) == {"count": 3, "ok_count": 2, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "max_response_time_ms": 300, "urls": ["https://a.example", "https://b.example", "https://c.example"]}, str(led.summarize(led.parse_ledger_text(LEDGER))))
check("trailing data ignored", led.parse_ledger_text(rec("https://a.example", 200, 1) + "extra")[0]["url"] == "https://a.example")
for label, text in [("empty", ""), ("blank", "\n"), ("duplicate", LEDGER + rec("https://a.example", 200, 1)), ("bad code", rec("https://x.example", 600, 1)), ("ftp", rec("ftp://x.example", 200, 1)), ("malformed", "{nope")]:
    try:
        led.parse_ledger_text(text); check("summary rejected " + label, False)
    except ValueError:
        check("summary rejected " + label, True)

# merge_ledgers
merged = mg.run_merge(LEDGER, OTHER) if hasattr(mg, "run_merge") else None
check("merge valid count", merged is not None and merged["count"] == 4 and merged["urls"][-1] == "https://d.example", str(merged))
try:
    mg.run_merge(LEDGER, LEDGER); check("merge cross duplicate rejected", False)
except ValueError:
    check("merge cross duplicate rejected", True)

# filter_ledgers: logic
def urls(records):
    return [r["url"] for r in records]

check("filter no flags all", urls(fl.run_filter(LEDGER)) == ["https://a.example", "https://b.example", "https://c.example"])
check("filter min-status 200", urls(fl.run_filter(LEDGER, min_status=200)) == ["https://a.example", "https://b.example", "https://c.example"])
check("filter min-status 201", urls(fl.run_filter(LEDGER, min_status=201)) == ["https://b.example", "https://c.example"])
check("filter max-status 204", urls(fl.run_filter(LEDGER, max_status=204)) == ["https://a.example", "https://c.example"])
check("filter status range 200-299", urls(fl.run_filter(LEDGER, min_status=200, max_status=299)) == ["https://a.example", "https://c.example"])
check("filter min-time 200", urls(fl.run_filter(LEDGER, min_time_ms=200)) == ["https://b.example", "https://c.example"])
check("filter min-time 200.5 float", urls(fl.run_filter(LEDGER, min_time_ms=200.5)) == ["https://b.example"])
check("filter combined status+time", urls(fl.run_filter(LEDGER, min_status=200, max_status=299, min_time_ms=150)) == ["https://c.example"])
check("filter inclusive boundary", urls(fl.run_filter(LEDGER, min_status=404, max_status=404, min_time_ms=300)) == ["https://b.example"])
check("filter preserves order", urls(fl.run_filter(LEDGER, min_status=200)) == ["https://a.example", "https://b.example", "https://c.example"])
for label, kw in [("no match status", {"min_status": 500}), ("no match time", {"min_time_ms": 999})]:
    try:
        fl.run_filter(LEDGER, **kw); check("filter rejected " + label, False)
    except ValueError:
        check("filter rejected " + label, True)
for label, text in [("empty", ""), ("duplicate", LEDGER + rec("https://a.example", 200, 1)), ("bad record", rec("https://x.example", 99, 1))]:
    try:
        fl.run_filter(text); check("filter rejected " + label, False)
    except ValueError:
        check("filter rejected " + label, True)

# parse_args
check("parse_args flags before file", fl.parse_args(["--min-status", "200", "--max-status=299", "--min-time-ms", "10", "x.jsonl"]) == ("x.jsonl", 200, 299, 10.0))
check("parse_args flag after file", fl.parse_args(["x.jsonl", "--min-time-ms=5"]) == ("x.jsonl", None, None, 5.0))
check("parse_args no flags", fl.parse_args(["x.jsonl"]) == ("x.jsonl", None, None, None))
for label, args in [("no args", []), ("two files", ["a.jsonl", "b.jsonl"]), ("unknown flag", ["--bogus", "1", "x.jsonl"]), ("missing flag value", ["--min-status"]), ("status float", ["--min-status", "200.5", "x.jsonl"]), ("status low", ["--min-status", "99", "x.jsonl"]), ("status high", ["--max-status", "600", "x.jsonl"]), ("time negative", ["--min-time-ms", "-1", "x.jsonl"]), ("time nan", ["--min-time-ms", "nan", "x.jsonl"]), ("time inf", ["--min-time-ms", "inf", "x.jsonl"]), ("min>max", ["--min-status", "300", "--max-status", "200", "x.jsonl"])]:
    try:
        fl.parse_args(args); check("parse_args rejected " + label, False)
    except ValueError:
        check("parse_args rejected " + label, True)

# CLI
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "checks.jsonl"); open(p, "w").write(LEDGER)
    bad = os.path.join(td, "bad.jsonl"); open(bad, "w").write(rec("https://x.example", 600, 1))
    empty = os.path.join(td, "empty.jsonl"); open(empty, "w").write("")
    before = sorted(os.listdir(td))
    r = run_cli("filter_ledgers.py", ["--min-status", "200", "--max-status", "299", p])
    lines = r.stdout.strip().splitlines() if r.stdout.strip() else []
    check("CLI valid exits 0", r.returncode == 0, r.stdout + r.stderr)
    check("CLI valid JSONL matches", [json.loads(x)["url"] for x in lines] == ["https://a.example", "https://c.example"], repr(r.stdout))
    r = run_cli("filter_ledgers.py", ["--min-time-ms=200", p])
    check("CLI equals-flag valid", r.returncode == 0 and len(r.stdout.strip().splitlines()) == 2)
    r = run_cli("filter_ledgers.py", [p])
    check("CLI no flags prints all", r.returncode == 0 and len(r.stdout.strip().splitlines()) == 3)
    for label, args in [("no match", ["--min-status", "500", p]), ("bad file", [bad]), ("empty file", [empty]), ("missing", [os.path.join(td, "nope.jsonl")]), ("no args", []), ("two files", [p, p]), ("unknown flag", ["--bogus", p]), ("min>max", ["--min-status", "300", "--max-status", "200", p])]:
        r = run_cli("filter_ledgers.py", args)
        check("CLI %s exits 2 empty stdout" % label, r.returncode == 2 and r.stdout == "", repr(r.stdout) + r.stderr)
    r = run_cli("filter_ledgers.py", [], stdin_text=LEDGER)
    check("stdin not read exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli("filter_ledgers.py", [p], stdin_text="garbage")
    check("stdin ignored when file given", r.returncode == 0)
    check("no writes after CLI cases", sorted(os.listdir(td)) == before)
    r = run_cli("ledger_summary.py", [p])
    check("ledger_summary CLI still works", r.returncode == 0 and json.loads(r.stdout)["count"] == 3)
    r = run_cli("merge_ledgers.py", [p, p])
    check("merge CLI duplicate exits 2 empty stdout", r.returncode == 2 and r.stdout == "")

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
