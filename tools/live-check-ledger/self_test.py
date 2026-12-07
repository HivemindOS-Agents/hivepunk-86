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
import validate_ledger as vl
import diff_ledger as dl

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
SHUFFLED = rec("https://c.example", 404, 200) + "\n" + rec("https://a.example", 200, 300) + "\n" + rec("https://b.example", 404, 100) + "\n" + rec("https://d.example", 200, 100) + "\n"
BEFORE = rec("https://gone.example", 200, 100) + "\n" + rec("https://shift.example", 200, 100) + "\n" + rec("https://same.example", 404, 50) + "\n" + rec("https://time.example", 200, 100) + "\n"
AFTER = rec("https://same.example", 404, 50) + "\n" + rec("https://shift.example", 500, 100) + "\n" + rec("https://time.example", 200, 999) + "\n" + rec("https://new.example", 201, 10) + "\n"

check("summary valid", led.summarize(led.parse_ledger_text(LEDGER)) == {"count": 3, "ok_count": 2, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "max_response_time_ms": 300, "urls": ["https://a.example", "https://b.example", "https://c.example"]})
check("trailing data ignored", led.parse_ledger_text(rec("https://a.example", 200, 1) + "extra")[0]["url"] == "https://a.example")
for label, text in [("empty", ""), ("duplicate", LEDGER + rec("https://a.example", 200, 1)), ("bad code", rec("https://x.example", 600, 1))]:
    try:
        led.parse_ledger_text(text); check("summary rejected " + label, False)
    except ValueError:
        check("summary rejected " + label, True)
merged = mg.run_merge(LEDGER, OTHER)
check("merge valid count", merged["count"] == 4 and merged["urls"][-1] == "https://d.example")
try:
    mg.run_merge(LEDGER, LEDGER); check("merge cross duplicate rejected", False)
except ValueError:
    check("merge cross duplicate rejected", True)
def urls(records):
    return [r["url"] for r in records]
check("filter no flags all", urls(fl.run_filter(LEDGER)) == ["https://a.example", "https://b.example", "https://c.example"])
check("filter combined", urls(fl.run_filter(LEDGER, min_status=200, max_status=299, min_time_ms=150)) == ["https://c.example"])
check("sort by url default", urls(sl.run_sort(SHUFFLED)) == ["https://a.example", "https://b.example", "https://c.example", "https://d.example"])
check("sort by status stable", urls(sl.run_sort(SHUFFLED, by="status_code")) == ["https://a.example", "https://d.example", "https://c.example", "https://b.example"])
check("sort by time reverse stable", urls(sl.run_sort(SHUFFLED, by="response_time_ms", reverse=True)) == ["https://a.example", "https://c.example", "https://b.example", "https://d.example"])
for label, text in [("empty", ""), ("duplicate", SHUFFLED + rec("https://a.example", 200, 1)), ("bad", rec("https://x.example", 99, 1))]:
    try:
        sl.run_sort(text); check("sort rejected " + label, False)
    except ValueError:
        check("sort rejected " + label, True)
check("sort parse_args defaults", sl.parse_args(["x.jsonl"]) == ("x.jsonl", "url", False, "jsonl"))
check("sort parse_args json", sl.parse_args(["--by", "status_code", "--reverse", "--format", "json", "x.jsonl"]) == ("x.jsonl", "status_code", True, "json"))
check("sort parse_args equals after file", sl.parse_args(["x.jsonl", "--format=json", "--by=response_time_ms"]) == ("x.jsonl", "response_time_ms", False, "json"))
check("sort parse_args jsonl explicit", sl.parse_args(["--format=jsonl", "x.jsonl"]) == ("x.jsonl", "url", False, "jsonl"))
for label, args in [("no args", []), ("two files", ["a.jsonl", "b.jsonl"]), ("unknown", ["--bogus", "x.jsonl"]), ("bad by", ["--by", "bogus", "x.jsonl"]), ("bad format", ["--format", "xml", "x.jsonl"]), ("bad format equals", ["--format=", "x.jsonl"]), ("missing format", ["--format"]), ("missing by", ["--by"]), ("reverse value", ["--reverse=true", "x.jsonl"])]:
    try:
        sl.parse_args(args); check("sort parse_args rejected " + label, False)
    except ValueError:
        check("sort parse_args rejected " + label, True)
check("aggregate LEDGER", ag.run_aggregate(LEDGER) == {"count": 3, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "median_response_time_ms": 200, "min_response_time_ms": 100, "max_response_time_ms": 300})
check("aggregate even median", ag.run_aggregate(rec("https://a.example", 200, 100) + "\n" + rec("https://b.example", 200, 300))["median_response_time_ms"] == 200.0)
for label, text in [("empty", ""), ("duplicate", LEDGER + rec("https://a.example", 200, 1)), ("bad", rec("https://x.example", 99, 1))]:
    try:
        ag.run_aggregate(text); check("aggregate rejected " + label, False)
    except ValueError:
        check("aggregate rejected " + label, True)
check("aggregate parse_args default", ag.parse_args(["x.jsonl"]) == ("x.jsonl", "json"))
check("aggregate parse_args json", ag.parse_args(["--format", "json", "x.jsonl"]) == ("x.jsonl", "json"))
check("aggregate parse_args jsonl after", ag.parse_args(["x.jsonl", "--format=jsonl"]) == ("x.jsonl", "jsonl"))
for label, args in [("no args", []), ("two files", ["a.jsonl", "b.jsonl"]), ("unknown", ["--bogus", "x.jsonl"]), ("bad format", ["--format", "yaml", "x.jsonl"]), ("bad format equals", ["--format=", "x.jsonl"]), ("missing format", ["--format"]), ("single dash", ["-"])]:
    try:
        ag.parse_args(args); check("aggregate parse_args rejected " + label, False)
    except ValueError:
        check("aggregate parse_args rejected " + label, True)
valid_report = vl.run_validate(LEDGER, "checks.jsonl")
check("validate valid report", valid_report == {"file": "checks.jsonl", "line_count": 3, "valid_count": 3, "invalid_count": 0, "by_status": {"200": 1, "204": 1, "404": 1}, "urls": ["https://a.example", "https://b.example", "https://c.example"], "errors": []}, repr(valid_report))
mixed = vl.run_validate(rec("https://a.example", 200, 100) + "\nnot json\n" + rec("https://x.example", 600, 1) + "\n" + rec("https://a.example", 200, 1) + "\n\n", "mixed.jsonl")
check("validate mixed counts", mixed["line_count"] == 5 and mixed["valid_count"] == 1 and mixed["invalid_count"] == 4, repr(mixed))
check("validate mixed error lines", [e["line"] for e in mixed["errors"]] == [2, 3, 4, 5] and mixed["urls"] == ["https://a.example"])
check("validate missing field line", vl.run_validate(json.dumps({"url": "https://a.example", "status_code": 200}) + "\n")["invalid_count"] == 1)
check("validate extra field line", vl.run_validate(json.dumps({"url": "https://a.example", "status_code": 200, "response_time_ms": 1, "extra": 1}) + "\n")["invalid_count"] == 1)
empty_report = vl.run_validate("", "empty.jsonl")
check("validate empty report", empty_report["line_count"] == 0 and empty_report["valid_count"] == 0 and empty_report["invalid_count"] == 1 and empty_report["errors"][0]["line"] == 0, repr(empty_report))
check("validate parse_args ok", vl.parse_args(["x.jsonl"]) == "x.jsonl")
for label, args in [("no args", []), ("two files", ["a.jsonl", "b.jsonl"]), ("flag", ["--bogus"]), ("flag file", ["--bogus", "x.jsonl"])]:
    try:
        vl.parse_args(args); check("validate parse_args rejected " + label, False)
    except ValueError:
        check("validate parse_args rejected " + label, True)
check("diff valid", dl.run_diff(BEFORE, AFTER) == {"added": ["https://new.example"], "removed": ["https://gone.example"], "changed": [{"url": "https://shift.example", "from": {"status_code": 200, "response_time_ms": 100}, "to": {"status_code": 500, "response_time_ms": 100}}, {"url": "https://time.example", "from": {"status_code": 200, "response_time_ms": 100}, "to": {"status_code": 200, "response_time_ms": 999}}], "unchanged_count": 1}, repr(dl.run_diff(BEFORE, AFTER)))
check("diff identical", dl.run_diff(LEDGER, LEDGER) == {"added": [], "removed": [], "changed": [], "unchanged_count": 3})
check("diff disjoint", dl.run_diff(LEDGER, OTHER) == {"added": ["https://d.example"], "removed": ["https://a.example", "https://b.example", "https://c.example"], "changed": [], "unchanged_count": 0})
check("diff added order after-file", dl.run_diff(rec("https://a.example", 200, 1), rec("https://z.example", 200, 1) + "\n" + rec("https://y.example", 200, 1) + "\n" + rec("https://a.example", 200, 1))["added"] == ["https://z.example", "https://y.example"])
check("diff removed order before-file", dl.run_diff(rec("https://z.example", 200, 1) + "\n" + rec("https://y.example", 200, 1) + "\n" + rec("https://a.example", 200, 1), rec("https://a.example", 200, 1))["removed"] == ["https://z.example", "https://y.example"])
for label, before, after in [("empty before", "", LEDGER), ("empty after", LEDGER, ""), ("duplicate before", LEDGER + rec("https://a.example", 200, 1), LEDGER), ("duplicate after", LEDGER, LEDGER + rec("https://a.example", 200, 1)), ("bad after", LEDGER, rec("https://x.example", 99, 1)), ("bad before", rec("https://x.example", 99, 1), LEDGER)]:
    try:
        dl.run_diff(before, after); check("diff rejected " + label, False)
    except ValueError:
        check("diff rejected " + label, True)
check("diff parse_args ok", dl.parse_args(["a.jsonl", "b.jsonl"]) == ("a.jsonl", "b.jsonl"))
for label, args in [("no args", []), ("one arg", ["a.jsonl"]), ("three args", ["a.jsonl", "b.jsonl", "c.jsonl"]), ("flag", ["--bogus", "b.jsonl"]), ("flag second", ["a.jsonl", "--bogus"])]:
    try:
        dl.parse_args(args); check("diff parse_args rejected " + label, False)
    except ValueError:
        check("diff parse_args rejected " + label, True)
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "checks.jsonl"); open(p, "w").write(LEDGER)
    s = os.path.join(td, "shuffled.jsonl"); open(s, "w").write(SHUFFLED)
    bad = os.path.join(td, "bad.jsonl"); open(bad, "w").write(rec("https://x.example", 600, 1))
    empty = os.path.join(td, "empty.jsonl"); open(empty, "w").write("")
    dup = os.path.join(td, "dup.jsonl"); open(dup, "w").write(LEDGER + rec("https://a.example", 200, 1))
    before_p = os.path.join(td, "before.jsonl"); open(before_p, "w").write(BEFORE)
    after_p = os.path.join(td, "after.jsonl"); open(after_p, "w").write(AFTER)
    before = sorted(os.listdir(td))
    agg_expected = {"count": 3, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "median_response_time_ms": 200, "min_response_time_ms": 100, "max_response_time_ms": 300}
    r = run_cli("aggregate_ledgers.py", [p])
    check("aggregate CLI default unchanged", r.returncode == 0 and json.loads(r.stdout) == agg_expected, r.stdout + r.stderr)
    r2 = run_cli("aggregate_ledgers.py", ["--format", "json", p])
    check("aggregate CLI --format json one object", r2.returncode == 0 and json.loads(r2.stdout) == agg_expected and r2.stdout == r.stdout, r2.stdout + r2.stderr)
    r3 = run_cli("aggregate_ledgers.py", [p, "--format=jsonl"])
    check("aggregate CLI --format jsonl one line object", r3.returncode == 0 and len(r3.stdout.strip().splitlines()) == 1 and json.loads(r3.stdout) == agg_expected, r3.stdout + r3.stderr)
    for label, args in [("bad format", ["--format", "xml", p]), ("bad format equals", ["--format=", p]), ("bad file", [bad]), ("empty", [empty]), ("missing", [os.path.join(td, "nope.jsonl")]), ("no args", []), ("two files", [p, p]), ("unknown", ["--bogus", p])]:
        r = run_cli("aggregate_ledgers.py", args)
        check("aggregate CLI %s exits 2 empty stdout" % label, r.returncode == 2 and r.stdout == "", repr(r.stdout) + r.stderr)
    r = run_cli("aggregate_ledgers.py", [], stdin_text=LEDGER)
    check("aggregate stdin not read exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli("sort_ledgers.py", [s])
    check("sort CLI default JSONL unchanged", r.returncode == 0 and [json.loads(x)["url"] for x in r.stdout.strip().splitlines()] == ["https://a.example", "https://b.example", "https://c.example", "https://d.example"], r.stdout + r.stderr)
    rj = run_cli("sort_ledgers.py", ["--by", "status_code", "--format", "json", s])
    check("sort CLI --format json one object", rj.returncode == 0 and isinstance(json.loads(rj.stdout), dict) and [x["url"] for x in json.loads(rj.stdout)["records"]] == ["https://a.example", "https://d.example", "https://c.example", "https://b.example"], rj.stdout + rj.stderr)
    try:
        parsed, end = json.JSONDecoder().raw_decode(rj.stdout); check("sort json single value", rj.stdout[end:].strip() == "")
    except Exception as exc:
        check("sort json single value", False, str(exc))
    rj2 = run_cli("sort_ledgers.py", [s, "--format=jsonl"])
    check("sort CLI --format jsonl lines", rj2.returncode == 0 and len(rj2.stdout.strip().splitlines()) == 4)
    for label, args in [("bad format", ["--format", "xml", s]), ("bad format equals", ["--format=", s]), ("bad file", [bad]), ("empty", [empty]), ("missing", [os.path.join(td, "nope.jsonl")]), ("no args", []), ("two files", [s, s]), ("bad by", ["--by", "bogus", s])]:
        r = run_cli("sort_ledgers.py", args)
        check("sort CLI %s exits 2 empty stdout" % label, r.returncode == 2 and r.stdout == "", repr(r.stdout) + r.stderr)
    r = run_cli("sort_ledgers.py", [], stdin_text=SHUFFLED)
    check("sort stdin not read exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli("sort_ledgers.py", [s], stdin_text="garbage")
    check("sort stdin ignored when file given", r.returncode == 0)
    r = run_cli("validate_ledger.py", [p])
    check("validate CLI valid exits 0", r.returncode == 0 and json.loads(r.stdout)["valid_count"] == 3 and json.loads(r.stdout)["invalid_count"] == 0, r.stdout + r.stderr)
    r = run_cli("validate_ledger.py", [bad])
    check("validate CLI invalid exits 2 with report", r.returncode == 2 and json.loads(r.stdout)["invalid_count"] == 1 and json.loads(r.stdout)["errors"][0]["line"] == 1, r.stdout + r.stderr)
    r = run_cli("validate_ledger.py", [empty])
    check("validate CLI empty exits 2 with report", r.returncode == 2 and json.loads(r.stdout)["invalid_count"] == 1, r.stdout + r.stderr)
    for label, args in [("missing", [os.path.join(td, "nope.jsonl")]), ("no args", []), ("two args", [p, p]), ("flag", ["--bogus", p])]:
        r = run_cli("validate_ledger.py", args)
        check("validate CLI %s exits 2 empty stdout" % label, r.returncode == 2 and r.stdout == "", repr(r.stdout) + r.stderr)
    r = run_cli("validate_ledger.py", [], stdin_text=LEDGER)
    check("validate stdin not read exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli("validate_ledger.py", [p], stdin_text="garbage")
    check("validate stdin ignored when file given", r.returncode == 0)
    check("no writes after CLI cases", sorted(os.listdir(td)) == before)
    r = run_cli("ledger_summary.py", [p])
    check("ledger_summary CLI still works", r.returncode == 0 and json.loads(r.stdout)["count"] == 3)
    r = run_cli("merge_ledgers.py", [p, p])
    check("merge CLI duplicate exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli("filter_ledgers.py", ["--min-status", "200", "--max-status", "299", p])
    check("filter CLI still works", r.returncode == 0 and [json.loads(x)["url"] for x in r.stdout.strip().splitlines()] == ["https://a.example", "https://c.example"])
    before_diff = sorted(os.listdir(td))
    r = run_cli("diff_ledger.py", [before_p, after_p])
    check("diff CLI valid exits 0", r.returncode == 0 and json.loads(r.stdout) == dl.run_diff(BEFORE, AFTER), r.stdout + r.stderr)
    r = run_cli("diff_ledger.py", [p, p])
    check("diff CLI identical exits 0", r.returncode == 0 and json.loads(r.stdout) == {"added": [], "removed": [], "changed": [], "unchanged_count": 3}, r.stdout + r.stderr)
    for label, args in [("bad second", [p, bad]), ("bad first", [bad, p]), ("dup first", [dup, p]), ("dup second", [p, dup]), ("empty first", [empty, p]), ("empty second", [p, empty]), ("missing first", [os.path.join(td, "nope.jsonl"), p]), ("missing second", [p, os.path.join(td, "nope.jsonl")]), ("no args", []), ("one arg", [p]), ("three args", [p, p, p]), ("flag", ["--bogus", p])]:
        r = run_cli("diff_ledger.py", args)
        check("diff CLI %s exits 2 empty stdout" % label, r.returncode == 2 and r.stdout == "", repr(r.stdout) + r.stderr)
    r = run_cli("diff_ledger.py", [], stdin_text=LEDGER)
    check("diff stdin not read exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli("diff_ledger.py", [before_p, after_p], stdin_text="garbage")
    check("diff stdin ignored when files given exits 0", r.returncode == 0)
    check("no writes after diff CLI cases", sorted(os.listdir(td)) == before_diff)
print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
