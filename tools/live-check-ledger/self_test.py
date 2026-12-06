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
import sort_ledgers as sl
import aggregate_ledgers as ag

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
check("filter min-status 201", urls(fl.run_filter(LEDGER, min_status=201)) == ["https://b.example", "https://c.example"])
check("filter max-status 204", urls(fl.run_filter(LEDGER, max_status=204)) == ["https://a.example", "https://c.example"])
check("filter status range 200-299", urls(fl.run_filter(LEDGER, min_status=200, max_status=299)) == ["https://a.example", "https://c.example"])
check("filter min-time 200", urls(fl.run_filter(LEDGER, min_time_ms=200)) == ["https://b.example", "https://c.example"])
check("filter combined status+time", urls(fl.run_filter(LEDGER, min_status=200, max_status=299, min_time_ms=150)) == ["https://c.example"])
check("filter inclusive boundary", urls(fl.run_filter(LEDGER, min_status=404, max_status=404, min_time_ms=300)) == ["https://b.example"])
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
check("filter parse_args", fl.parse_args(["--min-status", "200", "--max-status=299", "x.jsonl"]) == ("x.jsonl", 200, 299, None))
for label, args in [("no args", []), ("two files", ["a.jsonl", "b.jsonl"]), ("unknown flag", ["--bogus", "1", "x.jsonl"]), ("min>max", ["--min-status", "300", "--max-status", "200", "x.jsonl"])]:
    try:
        fl.parse_args(args); check("filter parse_args rejected " + label, False)
    except ValueError:
        check("filter parse_args rejected " + label, True)

# sort_ledgers: logic
SHUFFLED = rec("https://c.example", 404, 200) + "\n" + rec("https://a.example", 200, 300) + "\n" + rec("https://b.example", 404, 100) + "\n" + rec("https://d.example", 200, 100) + "\n"
check("sort by url default", urls(sl.run_sort(SHUFFLED)) == ["https://a.example", "https://b.example", "https://c.example", "https://d.example"])
check("sort by url explicit", urls(sl.run_sort(SHUFFLED, by="url")) == ["https://a.example", "https://b.example", "https://c.example", "https://d.example"])
check("sort by url reverse", urls(sl.run_sort(SHUFFLED, by="url", reverse=True)) == ["https://d.example", "https://c.example", "https://b.example", "https://a.example"])
check("sort by status_code stable", urls(sl.run_sort(SHUFFLED, by="status_code")) == ["https://a.example", "https://d.example", "https://c.example", "https://b.example"])
check("sort by status_code reverse stable", urls(sl.run_sort(SHUFFLED, by="status_code", reverse=True)) == ["https://c.example", "https://b.example", "https://a.example", "https://d.example"])
check("sort by time stable", urls(sl.run_sort(SHUFFLED, by="response_time_ms")) == ["https://b.example", "https://d.example", "https://c.example", "https://a.example"])
check("sort by time reverse stable", urls(sl.run_sort(SHUFFLED, by="response_time_ms", reverse=True)) == ["https://a.example", "https://c.example", "https://b.example", "https://d.example"])
check("sort LEDGER by status", urls(sl.run_sort(LEDGER, by="status_code")) == ["https://a.example", "https://c.example", "https://b.example"])
check("sort single record", urls(sl.run_sort(rec("https://a.example", 100, 0))) == ["https://a.example"])
check("sort float times", urls(sl.run_sort(rec("https://a.example", 200, 1.5) + "\n" + rec("https://b.example", 200, 1.25), by="response_time_ms")) == ["https://b.example", "https://a.example"])
check("sort preserves record values", sl.run_sort(SHUFFLED)[0] == {"url": "https://a.example", "status_code": 200, "response_time_ms": 300})
for label, text in [("empty", ""), ("blank", "\n"), ("duplicate", SHUFFLED + rec("https://a.example", 200, 1)), ("bad record", rec("https://x.example", 99, 1)), ("malformed", "{nope")]:
    try:
        sl.run_sort(text); check("sort rejected " + label, False)
    except ValueError:
        check("sort rejected " + label, True)
try:
    sl.run_sort(LEDGER, by="bogus"); check("sort rejected bad by in run_sort", False)
except ValueError:
    check("sort rejected bad by in run_sort", True)
check("sort parse_args flags before file", sl.parse_args(["--by", "status_code", "--reverse", "x.jsonl"]) == ("x.jsonl", "status_code", True))
check("sort parse_args equals and after file", sl.parse_args(["x.jsonl", "--by=response_time_ms"]) == ("x.jsonl", "response_time_ms", False))
check("sort parse_args defaults", sl.parse_args(["x.jsonl"]) == ("x.jsonl", "url", False))
check("sort parse_args reverse only", sl.parse_args(["--reverse", "x.jsonl"]) == ("x.jsonl", "url", True))
for label, args in [("no args", []), ("two files", ["a.jsonl", "b.jsonl"]), ("unknown flag", ["--bogus", "x.jsonl"]), ("bad by", ["--by", "bogus", "x.jsonl"]), ("bad by equals", ["--by=", "x.jsonl"]), ("missing by value", ["--by"]), ("reverse with value", ["--reverse=true", "x.jsonl"]), ("single dash flag", ["-r", "x.jsonl"])]:
    try:
        sl.parse_args(args); check("sort parse_args rejected " + label, False)
    except ValueError:
        check("sort parse_args rejected " + label, True)

# aggregate_ledgers: logic
check("aggregate LEDGER", ag.run_aggregate(LEDGER) == {"count": 3, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "median_response_time_ms": 200, "min_response_time_ms": 100, "max_response_time_ms": 300}, str(ag.run_aggregate(LEDGER)))
EVEN = rec("https://a.example", 200, 100) + "\n" + rec("https://b.example", 200, 300) + "\n"
check("aggregate even median", ag.run_aggregate(EVEN) == {"count": 2, "by_status": {"200": 2}, "mean_response_time_ms": 200.0, "median_response_time_ms": 200.0, "min_response_time_ms": 100, "max_response_time_ms": 300}, str(ag.run_aggregate(EVEN)))
check("aggregate even odd-sum median", ag.run_aggregate(rec("https://a.example", 200, 1) + "\n" + rec("https://b.example", 200, 2))["median_response_time_ms"] == 1.5)
check("aggregate single", ag.run_aggregate(rec("https://a.example", 100, 0)) == {"count": 1, "by_status": {"100": 1}, "mean_response_time_ms": 0.0, "median_response_time_ms": 0, "min_response_time_ms": 0, "max_response_time_ms": 0})
check("aggregate float times", ag.run_aggregate(rec("https://a.example", 200, 1.5) + "\n" + rec("https://b.example", 200, 1.25)) == {"count": 2, "by_status": {"200": 2}, "mean_response_time_ms": 1.375, "median_response_time_ms": 1.375, "min_response_time_ms": 1.25, "max_response_time_ms": 1.5})
check("aggregate by_status ordering", list(ag.run_aggregate(SHUFFLED)["by_status"].keys()) == ["200", "404"] and ag.run_aggregate(SHUFFLED)["by_status"] == {"200": 2, "404": 2})
check("aggregate shuffled stats", ag.run_aggregate(SHUFFLED)["median_response_time_ms"] == 150.0 and ag.run_aggregate(SHUFFLED)["mean_response_time_ms"] == 175.0 and ag.run_aggregate(SHUFFLED)["min_response_time_ms"] == 100 and ag.run_aggregate(SHUFFLED)["max_response_time_ms"] == 300)
for label, text in [("empty", ""), ("blank", "\n"), ("duplicate", LEDGER + rec("https://a.example", 200, 1)), ("bad record", rec("https://x.example", 99, 1)), ("malformed", "{nope"), ("negative time", rec("https://x.example", 200, -1))]:
    try:
        ag.run_aggregate(text); check("aggregate rejected " + label, False)
    except ValueError:
        check("aggregate rejected " + label, True)
check("aggregate parse_args", ag.parse_args(["x.jsonl"]) == "x.jsonl")
for label, args in [("no args", []), ("two files", ["a.jsonl", "b.jsonl"]), ("unknown flag", ["--bogus", "x.jsonl"]), ("invalid flag", ["--by", "url", "x.jsonl"]), ("single dash", ["-"])]:
    try:
        ag.parse_args(args); check("aggregate parse_args rejected " + label, False)
    except ValueError:
        check("aggregate parse_args rejected " + label, True)

# CLI
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "checks.jsonl"); open(p, "w").write(LEDGER)
    s = os.path.join(td, "shuffled.jsonl"); open(s, "w").write(SHUFFLED)
    bad = os.path.join(td, "bad.jsonl"); open(bad, "w").write(rec("https://x.example", 600, 1))
    empty = os.path.join(td, "empty.jsonl"); open(empty, "w").write("")
    before = sorted(os.listdir(td))
    r = run_cli("aggregate_ledgers.py", [p])
    check("aggregate CLI valid", r.returncode == 0 and json.loads(r.stdout) == {"count": 3, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "median_response_time_ms": 200, "min_response_time_ms": 100, "max_response_time_ms": 300}, r.stdout + r.stderr)
    r = run_cli("aggregate_ledgers.py", [s])
    check("aggregate CLI shuffled median", r.returncode == 0 and json.loads(r.stdout)["median_response_time_ms"] == 150.0)
    for label, args in [("bad file", [bad]), ("empty file", [empty]), ("missing", [os.path.join(td, "nope.jsonl")]), ("no args", []), ("two files", [p, p]), ("unknown flag", ["--bogus", p]), ("invalid flag", ["--by", "url", p])]:
        r = run_cli("aggregate_ledgers.py", args)
        check("aggregate CLI %s exits 2 empty stdout" % label, r.returncode == 2 and r.stdout == "", repr(r.stdout) + r.stderr)
    r = run_cli("aggregate_ledgers.py", [], stdin_text=LEDGER)
    check("aggregate stdin not read exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli("aggregate_ledgers.py", [p], stdin_text="garbage")
    check("aggregate stdin ignored when file given", r.returncode == 0)
    r = run_cli("filter_ledgers.py", ["--min-status", "200", "--max-status", "299", p])
    check("filter CLI valid", r.returncode == 0 and [json.loads(x)["url"] for x in r.stdout.strip().splitlines()] == ["https://a.example", "https://c.example"])
    r = run_cli("filter_ledgers.py", ["--min-status", "500", p])
    check("filter CLI no-match exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli("sort_ledgers.py", ["--by", "status_code", s])
    check("sort CLI status exits 0", r.returncode == 0, r.stdout + r.stderr)
    check("sort CLI status JSONL order", [json.loads(x)["url"] for x in r.stdout.strip().splitlines()] == ["https://a.example", "https://d.example", "https://c.example", "https://b.example"], repr(r.stdout))
    r = run_cli("sort_ledgers.py", ["--by=response_time_ms", "--reverse", s])
    check("sort CLI time reverse", r.returncode == 0 and [json.loads(x)["url"] for x in r.stdout.strip().splitlines()] == ["https://a.example", "https://c.example", "https://b.example", "https://d.example"])
    r = run_cli("sort_ledgers.py", [s])
    check("sort CLI default url", r.returncode == 0 and [json.loads(x)["url"] for x in r.stdout.strip().splitlines()] == ["https://a.example", "https://b.example", "https://c.example", "https://d.example"])
    r = run_cli("sort_ledgers.py", [s, "--by", "url"])
    check("sort CLI flag after file", r.returncode == 0)
    for label, args in [("bad file", [bad]), ("empty file", [empty]), ("missing", [os.path.join(td, "nope.jsonl")]), ("no args", []), ("two files", [s, s]), ("unknown flag", ["--bogus", s]), ("bad by", ["--by", "bogus", s]), ("missing by value", ["--by"])]:
        r = run_cli("sort_ledgers.py", args)
        check("sort CLI %s exits 2 empty stdout" % label, r.returncode == 2 and r.stdout == "", repr(r.stdout) + r.stderr)
    r = run_cli("sort_ledgers.py", [], stdin_text=SHUFFLED)
    check("sort stdin not read exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli("sort_ledgers.py", [s], stdin_text="garbage")
    check("sort stdin ignored when file given", r.returncode == 0)
    check("no writes after CLI cases", sorted(os.listdir(td)) == before)
    r = run_cli("ledger_summary.py", [p])
    check("ledger_summary CLI still works", r.returncode == 0 and json.loads(r.stdout)["count"] == 3)
    r = run_cli("merge_ledgers.py", [p, p])
    check("merge CLI duplicate exits 2 empty stdout", r.returncode == 2 and r.stdout == "")

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
