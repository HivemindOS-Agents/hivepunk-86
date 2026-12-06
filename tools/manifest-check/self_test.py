#!/usr/bin/env python3
"""Self-test for manifest_check.py (stdlib only, no network)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "manifest_check.py")
sys.path.insert(0, HERE)
import manifest_check as m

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


VALID = {"planned_files": ["out/a.mcp.json", "out/b.mcp.json"], "count": 2, "urls": ["https://huggingface.co/spaces/alice/one", "https://huggingface.co/spaces/bob/two"]}

# --- unit: valid ---
check("valid manifest passes", m.validate_manifest(VALID) == [], repr(m.validate_manifest(VALID)))
check("empty manifest (count 0) passes", m.validate_manifest({"planned_files": [], "count": 0, "urls": []}) == [])
check("http url passes", m.validate_manifest({"planned_files": ["a"], "count": 1, "urls": ["http://example.com/x"]}) == [])

# --- unit: count mismatch ---
bad = dict(VALID); bad["count"] = 1
check("count mismatch vs both lists rejected", len(m.validate_manifest(bad)) >= 1)
bad = dict(VALID); bad["count"] = 3
check("count too large rejected", len(m.validate_manifest(bad)) >= 1)
bad = {"planned_files": ["a", "b"], "count": 2, "urls": ["https://example.com/only"]}
check("count matches planned but not urls rejected", any("len(urls)" in e for e in m.validate_manifest(bad)))
bad = {"planned_files": ["a"], "count": 2, "urls": ["https://example.com/a", "https://example.com/b"]}
check("count matches urls but not planned rejected", any("len(planned_files)" in e for e in m.validate_manifest(bad)))
bad = dict(VALID); bad["count"] = "2"
check("count as string rejected", len(m.validate_manifest(bad)) >= 1)
bad = dict(VALID); bad["count"] = True
check("count as bool rejected", len(m.validate_manifest(bad)) >= 1)

# --- unit: duplicates ---
bad = {"planned_files": ["a", "a"], "count": 2, "urls": ["https://example.com/a", "https://example.com/b"]}
check("duplicate planned_files rejected", any("duplicate" in e for e in m.validate_manifest(bad)))
check("duplicate urls allowed (only planned_files checked)", m.validate_manifest({"planned_files": ["a", "b"], "count": 2, "urls": ["https://example.com/a", "https://example.com/a"]}) == [])

# --- unit: bad urls ---
for label, url in [("ftp scheme", "ftp://example.com/a"), ("no scheme", "example.com/a"), ("relative", "/spaces/a/b"), ("empty host", "https:///path"), ("credentials", "https://u:p@example.com/a"), ("empty string", ""), ("non-string", 42)]:
    bad = {"planned_files": ["a"], "count": 1, "urls": [url]}
    check("bad url rejected: " + label, len(m.validate_manifest(bad)) >= 1)

# --- unit: multi-space ---
bad = {"planned_files": ["a"], "count": 1, "urls": ["https://example.com/a b"]}
check("url containing a space rejected", len(m.validate_manifest(bad)) >= 1)
bad = {"planned_files": ["a"], "count": 1, "urls": ["https://example.com/a  b"]}
check("url containing multiple spaces rejected", len(m.validate_manifest(bad)) >= 1)
bad = {"planned_files": ["a"], "count": 1, "urls": ["  https://example.com/a"]}
check("url with leading spaces rejected", len(m.validate_manifest(bad)) >= 1)
bad = {"planned_files": ["a"], "count": 1, "urls": ["https://example.com/a\tb"]}
check("url containing tab rejected", len(m.validate_manifest(bad)) >= 1)
check("multi-space pretty JSON text still valid", m.validate_manifest(json.loads('{  "planned_files" :  [ "a" ] ,   "count" : 1 ,  "urls" : [ "https://example.com/a" ]  }')) == [])

# --- unit: shape ---
check("non-object rejected", m.validate_manifest([1, 2]) != [])
check("missing key rejected", m.validate_manifest({"planned_files": [], "count": 0}) != [])
check("extra key rejected", m.validate_manifest(dict(VALID, extra=1)) != [])
check("planned_files not a list rejected", m.validate_manifest({"planned_files": "a", "count": 1, "urls": ["https://example.com/a"]}) != [])
check("empty planned_files entry rejected", m.validate_manifest({"planned_files": [""], "count": 1, "urls": ["https://example.com/a"]}) != [])

# --- CLI ---
with tempfile.TemporaryDirectory() as td:
    good = os.path.join(td, "good.json")
    open(good, "w").write(json.dumps(VALID, indent=2))
    before = sorted(os.listdir(td))
    r = run_cli([good])
    check("CLI valid exits 0", r.returncode == 0 and "ok" in r.stdout, r.stdout + r.stderr)
    check("CLI valid writes nothing", sorted(os.listdir(td)) == before)
    spaced = os.path.join(td, "spaced.json")
    open(spaced, "w").write('{  "planned_files" :  [ "out/a.mcp.json" ,  "out/b.mcp.json" ] ,  "count" : 2 ,  "urls" : [ "https://example.com/a" ,  "https://example.com/b" ]  }')
    r = run_cli([spaced])
    check("CLI multi-space JSON file exits 0", r.returncode == 0, r.stdout + r.stderr)
    mismatch = os.path.join(td, "mismatch.json")
    open(mismatch, "w").write(json.dumps(dict(VALID, count=5)))
    r = run_cli([mismatch])
    check("CLI count-mismatch exits 2, empty stdout, writes nothing", r.returncode == 2 and r.stdout == "" and sorted(os.listdir(td)) == sorted(before + ["spaced.json", "mismatch.json"]))
    dup = os.path.join(td, "dup.json")
    open(dup, "w").write(json.dumps({"planned_files": ["a", "a"], "count": 2, "urls": ["https://example.com/a", "https://example.com/b"]}))
    r = run_cli([dup])
    check("CLI duplicate exits 2", r.returncode == 2 and r.stdout == "")
    badurl = os.path.join(td, "badurl.json")
    open(badurl, "w").write(json.dumps({"planned_files": ["a"], "count": 1, "urls": ["ftp://example.com/a"]}))
    r = run_cli([badurl])
    check("CLI bad-url exits 2", r.returncode == 2 and r.stdout == "")
    spaceurl = os.path.join(td, "spaceurl.json")
    open(spaceurl, "w").write(json.dumps({"planned_files": ["a"], "count": 1, "urls": ["https://example.com/a  b"]}))
    r = run_cli([spaceurl])
    check("CLI multi-space url exits 2", r.returncode == 2 and r.stdout == "")
    malformed = os.path.join(td, "mal.json")
    open(malformed, "w").write("{not json")
    r = run_cli([malformed])
    check("CLI malformed JSON exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli([os.path.join(td, "missing.json")])
    check("CLI missing file exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli([])
    check("CLI no args exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli([good, good])
    check("CLI two file args exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli([], stdin_text=json.dumps(VALID))
    check("CLI never reads stdin (no args + stdin still exits 2)", r.returncode == 2 and r.stdout == "")
    r = run_cli([good], stdin_text="garbage that must be ignored")
    check("CLI ignores stdin when file given", r.returncode == 0)
    r = run_cli(["--help"])
    check("CLI unknown flag treated as missing file exits 2", r.returncode == 2)

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
