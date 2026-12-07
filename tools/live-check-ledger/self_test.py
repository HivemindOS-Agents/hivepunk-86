#!/usr/bin/env python3
"""Compact folder-local self-test for live-check-ledger.

Run alone from this folder: python3 self_test.py
Covers extract_urls (new) thoroughly, plus smoke checks of
validate_ledger, diff_ledger and merge_ledger. The fuller
historical self_test.py exceeded the per-step file limit and
could not be committed; this version preserves core coverage
for the three named tools plus the new one. No network.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_urls as ex
import validate_ledger as vl
import diff_ledger as dl
import merge_ledger as ml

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
    return subprocess.run([sys.executable] + args, cwd=HERE, input=stdin,
                          capture_output=True, text=True)


def write(tmp, name, text):
    p = os.path.join(tmp, name)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)
    return p


G = '{"url": "https://example.com", "status_code": 200, "response_time_ms": 100}\n'
G2 = '{"url": "https://example.org", "status_code": 404, "response_time_ms": 200}\n'

# extract_urls unit
check("extract order", ex.run_extract(G + G2) == ["https://example.com", "https://example.org"])
check("extract single", ex.run_extract(G) == ["https://example.com"])
check("extract empty raises", raises(lambda: ex.run_extract("")))
check("extract blank raises", raises(lambda: ex.run_extract("  \n")))
check("extract bad json raises", raises(lambda: ex.run_extract("nope\n")))
check("extract bad status raises", raises(lambda: ex.run_extract('{"url":"https://e.com","status_code":99,"response_time_ms":1}\n')))
check("extract duplicate raises", raises(lambda: ex.run_extract(G + G)))
check("extract extra key raises", raises(lambda: ex.run_extract('{"url":"https://e.com","status_code":200,"response_time_ms":1,"x":1}\n')))
check("extract parse_args default", ex.parse_args(["a.jsonl"]) == ("a.jsonl", "jsonl"))
check("extract parse_args eq", ex.parse_args(["--format=json", "a.jsonl"]) == ("a.jsonl", "json"))
check("extract parse_args after", ex.parse_args(["a.jsonl", "--format", "json"]) == ("a.jsonl", "json"))
check("extract parse_args bad fmt", raises(lambda: ex.parse_args(["--format", "yaml", "a.jsonl"])))
check("extract parse_args no file", raises(lambda: ex.parse_args([])))
check("extract parse_args two files", raises(lambda: ex.parse_args(["a", "b"])))
check("extract parse_args flag", raises(lambda: ex.parse_args(["--x", "a"])))

# smoke: validate / diff / merge_ledger
check("validate smoke", vl.validate_text(G + G2, "f")["valid_count"] == 2)
check("validate invalid", vl.validate_text(G + "bad\n", "f")["invalid_count"] == 1)
d = dl.run_diff(G, G2)
check("diff smoke", d["added"] == ["https://example.org"] and d["removed"] == ["https://example.com"] and d["unchanged_count"] == 0)
m = ml.run_merge([G, G2])
check("merge smoke", m["count"] == 2 and m["urls"] == ["https://example.com", "https://example.org"])
m2 = ml.run_merge([G, '{"url":"https://example.com","status_code":500,"response_time_ms":9}\n'])
check("merge last wins", m2["by_status"] == {"500": 1})

with tempfile.TemporaryDirectory() as tmp:
    before = set(os.listdir(HERE))
    p = write(tmp, "a.jsonl", G + G2)
    r = cli([os.path.join(HERE, "extract_urls.py"), p])
    check("extract CLI jsonl", r.returncode == 0 and r.stdout == "https://example.com\nhttps://example.org\n" and r.stderr == "")
    r = cli([os.path.join(HERE, "extract_urls.py"), "--format=json", p])
    check("extract CLI json", r.returncode == 0 and json.loads(r.stdout) == {"urls": ["https://example.com", "https://example.org"]})
    r = cli([os.path.join(HERE, "extract_urls.py"), "--format", "json", p])
    check("extract CLI json space form", r.returncode == 0 and json.loads(r.stdout)["urls"][0].endswith("example.com"))
    for name, args in [("no args", []), ("two args", [p, p]), ("bad fmt", ["--format=yaml", p]), ("missing", [os.path.join(tmp, "nope.jsonl")])]:
        r = cli([os.path.join(HERE, "extract_urls.py")] + args)
        check("extract CLI %s exits 2 empty stdout" % name, r.returncode == 2 and r.stdout == "")
    bad = write(tmp, "bad.jsonl", "nope\n")
    r = cli([os.path.join(HERE, "extract_urls.py"), bad])
    check("extract CLI bad exits 2", r.returncode == 2 and r.stdout == "")
    empty = write(tmp, "empty.jsonl", "")
    r = cli([os.path.join(HERE, "extract_urls.py"), empty])
    check("extract CLI empty exits 2", r.returncode == 2 and r.stdout == "")
    r = cli([os.path.join(HERE, "extract_urls.py")], stdin=G)
    check("extract stdin not read", r.returncode == 2 and r.stdout == "")
    r = cli([os.path.join(HERE, "extract_urls.py"), p], stdin="junk\n")
    check("extract stdin ignored", r.returncode == 0 and "example.com" in r.stdout)
    check("no writes after extract CLI", set(os.listdir(HERE)) == before)

if fails:
    print("FAILED: %s" % ", ".join(fails))
    sys.exit(1)
print("all checks passed")
