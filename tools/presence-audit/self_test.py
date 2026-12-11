#!/usr/bin/env python3
"""Folder-local self-test for presence-audit CI workflow.
Run folder-alone: python3 self_test.py
Sockets blocked. Validates the workflow text/file and simulates
the workflow bash loop logic on temp fixture trees (the bash
itself is exercised only in GitHub Actions - see README)."""
import os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import presence_audit_ci as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError("network blocked")
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network blocked"))
fails = []; n = 0
def check(name, cond):
    global n; n += 1
    print(("ok " if cond else "FAIL ") + "%d. %s" % (n, name))
    if not cond: fails.append(name)
SCRIPT = os.path.join(HERE, "presence_audit_ci.py")
def cli(args):
    return subprocess.run([sys.executable, SCRIPT] + args, cwd=HERE, capture_output=True, text=True)

def simulate(root):
    """Mirror of workflow loop: returns (fail, ran, missing)."""
    fail = False; ran = []; missing = []
    dirs = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))
    if not dirs: return True, ran, missing
    for d in dirs:
        p = os.path.join(root, d)
        if not os.path.isfile(os.path.join(p, "self_test.py")):
            fail = True; missing.append(d); continue
        ran.append(d)
        r = subprocess.run([sys.executable, "self_test.py"], cwd=p, capture_output=True, text=True)
        if r.returncode != 0: fail = True
    return fail, ran, missing

GOOD = "import sys\nprint('fixture ok')\n"
BAD = "import sys\nsys.exit(3)\n"
# Workflow validation
check("embedded workflow structurally valid", m.validate(m.WORKFLOW) == [])
check("strict audit command exact", "python3 tools/presence-audit/presence_audit.py --strict tools/" in m.WORKFLOW)
check("triggers push and pull_request", "push:" in m.WORKFLOW and "pull_request:" in m.WORKFLOW)
check("runs each self_test alone in its folder", '(cd "$d" && python3 self_test.py)' in m.WORKFLOW)
check("fails on missing/misnamed", "missing or misnamed self_test.py" in m.WORKFLOW and 'exit "$fail"' in m.WORKFLOW)
check("no tabs", "\t" not in m.WORKFLOW)
wf = os.path.join(HERE, "presence-audit.yml")
check("presence-audit.yml present and identical to embedded", os.path.isfile(wf) and open(wf, encoding="utf-8").read() == m.WORKFLOW)
check("validator catches tab", m.validate(m.WORKFLOW.replace("name:", "\tname:", 1)) != [])
check("validator catches missing strict", m.validate(m.WORKFLOW.replace("--strict", "")) != [])
check("validator catches missing loop", m.validate(m.WORKFLOW.replace("self_test.py", "test.py")) != [])
r = cli([])
check("CLI --check exit0", r.returncode == 0 and r.stderr == "" and "workflow OK" in r.stdout)
r = cli(["--bogus"])
check("CLI bad arg exit2 empty stdout", r.returncode == 2 and r.stdout == "" and bool(r.stderr.strip()))
r = cli(["--write"])
check("CLI --write no value exit2 empty stdout", r.returncode == 2 and r.stdout == "")
with tempfile.TemporaryDirectory() as td:
    out = os.path.join(td, "sub", "presence-audit.yml")
    r = cli(["--write=" + out])
    check("CLI --write= creates exact workflow", r.returncode == 0 and open(out, encoding="utf-8").read() == m.WORKFLOW)
    # Simulated runner on fixture trees
    def tree(name, folders):
        base = os.path.join(td, name); os.makedirs(base)
        for d, files in folders.items():
            p = os.path.join(base, d); os.makedirs(p)
            for f, txt in files.items(): open(os.path.join(p, f), "w").write(txt)
        return base
    good = tree("good", {"a-tool": {"self_test.py": GOOD}, "b-tool": {"self_test.py": GOOD}})
    fail, ran, missing = simulate(good)
    check("simulate all-good passes, runs each alone", (fail, ran, missing) == (False, ["a-tool", "b-tool"], []))
    miss = tree("miss", {"a-tool": {"self_test.py": GOOD}, "b-tool": {"README.md": "x\n"}})
    fail, ran, missing = simulate(miss)
    check("simulate missing self_test.py fails", fail is True and missing == ["b-tool"] and ran == ["a-tool"])
    mis = tree("mis", {"a-tool": {"self-test.py": GOOD, "test_self.py": GOOD}})
    fail, ran, missing = simulate(mis)
    check("simulate misnamed self_test fails", fail is True and missing == ["a-tool"] and ran == [])
    bad = tree("bad", {"a-tool": {"self_test.py": BAD}, "b-tool": {"self_test.py": GOOD}})
    fail, ran, missing = simulate(bad)
    check("simulate non-zero self_test fails, others still run", fail is True and ran == ["a-tool", "b-tool"] and missing == [])
    empty = tree("empty", {})
    fail, ran, missing = simulate(empty)
    check("simulate no tool folders fails", fail is True and ran == [])
check("parse defaults", m.parse([]) == ("check", None))
check("parse write", m.parse(["--write", "x.yml"]) == ("write", "x.yml"))
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all checks passed")
