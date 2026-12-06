#!/usr/bin/env python3
"""Self-test for manifest_pipeline.py (stdlib only, no network)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "manifest_pipeline.py")
sys.path.insert(0, HERE)
import manifest_pipeline as m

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


U1 = "https://huggingface.co/spaces/alice/one"
U2 = "https://huggingface.co/spaces/bob/two"
EXPECTED = {"planned_files": ["hf-space-mcp-config-1.json", "hf-space-mcp-config-2.json"], "count": 2, "urls": [U1, U2]}

# valid
check("valid pipeline manifest", m.run_pipeline(U1 + "\n" + U2 + "\n") == EXPECTED)
check("valid single", m.run_pipeline(U1 + "\n")["count"] == 1)
check("blanks/comments ignored", m.run_pipeline("# hi\n\n" + U1 + "\n\n") == m.build_manifest([U1]))
man = m.run_pipeline(U1 + "\n" + U2 + "\n")
check("internal re-validation passes on built manifest", m.validate_manifest(man) == [])
check("manifest keys exact", set(man.keys()) == {"planned_files", "count", "urls"})
# internal re-validation actually rejects broken manifests
check("re-validation rejects count mismatch", m.validate_manifest(dict(EXPECTED, count=5)) != [])
check("re-validation rejects duplicate planned_files", m.validate_manifest({"planned_files": ["a", "a"], "count": 2, "urls": EXPECTED["urls"]}) != [])
check("re-validation rejects bad url", m.validate_manifest({"planned_files": ["a"], "count": 1, "urls": ["ftp://x/y"]}) != [])
check("re-validation rejects space in url", m.validate_manifest({"planned_files": ["a"], "count": 1, "urls": ["https://example.com/a b"]}) != [])
# duplicate
for label, text in [("exact", U1 + "\n" + U1), ("trailing slash", U1 + "\n" + U1 + "/"), ("case", U1 + "\nhttps://huggingface.co/spaces/ALICE/ONE")]:
    try:
        m.run_pipeline(text + "\n")
        check("duplicate rejected: " + label, False)
    except ValueError:
        check("duplicate rejected: " + label, True)
# bad URLs
for label, url in [("http", "http://huggingface.co/spaces/alice/one"), ("wrong host", "https://example.com/spaces/alice/one"), ("not space", "https://huggingface.co/alice/one"), ("credentials", "https://u:p@huggingface.co/spaces/alice/one"), ("query", U1 + "?x=1"), ("fragment", U1 + "#f"), ("whitespace", "https://huggingface.co/spaces/alice/o ne"), ("invalid segment", "https://huggingface.co/spaces/-alice/one")]:
    try:
        m.run_pipeline(url + "\n")
        check("bad url rejected: " + label, False, url)
    except ValueError:
        check("bad url rejected: " + label, True)
# empty
for label, text in [("empty", ""), ("blanks", "\n \n"), ("comments", "# a\n")]:
    try:
        m.run_pipeline(text)
        check("empty rejected: " + label, False)
    except ValueError:
        check("empty rejected: " + label, True)
# CLI + stdin-not-read + no-writes
with tempfile.TemporaryDirectory() as td:
    good = os.path.join(td, "good.txt")
    open(good, "w").write("# spaces\n\n" + U1 + "\n" + U2 + "\n")
    before = sorted(os.listdir(td))
    r = run_cli([good])
    check("CLI valid exits 0", r.returncode == 0, r.stdout + r.stderr)
    try:
        check("CLI valid manifest correct and re-valid", json.loads(r.stdout) == EXPECTED and m.validate_manifest(json.loads(r.stdout)) == [])
    except Exception as exc:
        check("CLI valid output JSON", False, str(exc))
    check("CLI valid writes nothing", sorted(os.listdir(td)) == before)
    dup = os.path.join(td, "dup.txt"); open(dup, "w").write(U1 + "\n" + U1 + "\n")
    r = run_cli([dup]); check("CLI duplicate exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    bad = os.path.join(td, "bad.txt"); open(bad, "w").write("https://example.com/spaces/alice/one\n")
    r = run_cli([bad]); check("CLI bad url exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    empty = os.path.join(td, "empty.txt"); open(empty, "w").write("# none\n\n")
    r = run_cli([empty]); check("CLI empty exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([os.path.join(td, "missing.txt")]); check("CLI missing exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([]); check("CLI no args exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([good, good]); check("CLI two args exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([], stdin_text=U1 + "\n"); check("stdin not read: no args + stdin exits 2", r.returncode == 2 and r.stdout == "")
    r = run_cli([good], stdin_text="garbage\n"); check("stdin ignored when file given", r.returncode == 0)
    check("no writes after all CLI cases", sorted(os.listdir(td)) == sorted(before + ["dup.txt", "bad.txt", "empty.txt"]))

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
