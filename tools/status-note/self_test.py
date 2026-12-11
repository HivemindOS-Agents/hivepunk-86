#!/usr/bin/env python3
"""Folder-alone self-test for status-note. Sockets blocked, temp fixtures only."""
import os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import status_note as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError("network blocked")
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network blocked"))
fails = []; n = 0
def check(name, cond):
    global n; n += 1
    print(("ok " if cond else "FAIL ") + "%d. %s" % (n, name))
    if not cond: fails.append(name)
def cli(args, cwd=HERE):
    return subprocess.run([sys.executable, os.path.join(HERE, "status_note.py")] + args, cwd=cwd, capture_output=True, text=True)

GOOD = "print('fixture ok')\n"
BAD = "import sys; print('no'); sys.exit(3)\n"
SLOW = "import time; time.sleep(10)\n"

def make(root, spec):
    os.makedirs(root, exist_ok=True)
    for name, files in spec.items():
        p = os.path.join(root, name); os.makedirs(p)
        for f, txt in files.items():
            with open(os.path.join(p, f), "w") as fh: fh.write(txt)
    return root

def good_files(test=GOOD):
    return {"self_test.py": test, "README.md": "run python3 self_test.py\n"}

with tempfile.TemporaryDirectory() as td:
    # --strict / scan regressions
    good = make(os.path.join(td, "good"), {"a-tool": good_files(), "b-tool": good_files()})
    entries = m.scan(good)
    check("scan good strict ok", m.strict_ok(entries) and m.strict_failures(entries) == [])
    r = cli([good]); check("CLI default exit0 lists tools", r.returncode == 0 and "a-tool: ok" in r.stdout)
    r = cli([good, "--strict"]); check("CLI strict pass exit0", r.returncode == 0 and r.stderr == "")
    notest = make(os.path.join(td, "notest"), {"a-tool": good_files(), "b-tool": {"README.md": "self_test.py noted but absent\n"}})
    check("strict catches missing self_test", m.strict_failures(m.scan(notest)) == ["b-tool"])
    r = cli([notest, "--strict"]); check("CLI strict missing exit1 still prints", r.returncode == 1 and "b-tool" in r.stdout)
    nomention = make(os.path.join(td, "nomention"), {"a-tool": {"self_test.py": GOOD, "README.md": "nothing\n"}})
    check("strict catches readme not mentioning", m.strict_failures(m.scan(nomention)) == ["a-tool"])
    r = cli([nomention, "--strict"]); check("CLI strict mention exit1", r.returncode == 1)
    # --run-self-tests library: pass
    res = m.run_self_tests(good, timeout=10)
    check("library run pass all", [x["status"] for x in res] == ["pass", "pass"] and m.run_self_tests_ok(res))
    check("library run returncodes 0", [x["returncode"] for x in res] == [0, 0])
    # cwd check: fixture passes only when run inside its own folder
    cwdtest = make(os.path.join(td, "cwd"), {"a-tool": {"self_test.py": "import os; assert os.path.basename(os.getcwd()) == 'a-tool'\n", "README.md": "self_test.py\n"}})
    check("library runs alone inside own folder", m.run_self_tests(cwdtest, timeout=10)[0]["status"] == "pass")
    # library: fail (non-zero), others still run
    bad = make(os.path.join(td, "bad"), {"a-tool": good_files(BAD), "b-tool": good_files()})
    res = m.run_self_tests(bad, timeout=10)
    check("library run fail status+code, continues", [(x["status"], x["returncode"]) for x in res] == [("fail", 3), ("pass", 0)] and not m.run_self_tests_ok(res))
    # library: missing
    res = m.run_self_tests(notest, timeout=10)
    check("library run missing status", [x["status"] for x in res] == ["pass", "missing"] and res[1]["returncode"] is None)
    check("library run missing not ok", not m.run_self_tests_ok(res))
    # library: timeout
    slow = make(os.path.join(td, "slow"), {"a-tool": good_files(SLOW), "b-tool": good_files()})
    res = m.run_self_tests(slow, timeout=1)
    check("library run timeout status, continues", [x["status"] for x in res] == ["timeout", "pass"] and res[0]["returncode"] is None)
    # entries form equivalent to path form
    check("library accepts entries", m.run_self_tests(m.scan(good), timeout=10)[0]["status"] == "pass")
    check("library empty vacuous ok", m.run_self_tests_ok([]) is True)
    try:
        m.run_self_tests(good, timeout=0); raised = False
    except ValueError: raised = True
    check("library bad timeout ValueError", raised)
    # --run-self-tests CLI
    r = cli([good, "--run-self-tests"]); check("CLI run pass exit0", r.returncode == 0 and "a-tool: self_test=pass" in r.stdout)
    r = cli([bad, "--run-self-tests"]); check("CLI run fail exit1", r.returncode == 1 and "a-tool: self_test=fail exit=3" in r.stdout and "b-tool: self_test=pass" in r.stdout)
    r = cli([notest, "--run-self-tests"]); check("CLI run missing exit1", r.returncode == 1 and "b-tool: self_test=missing" in r.stdout)
    r = cli([slow, "--run-self-tests", "--timeout", "1"]); check("CLI run timeout exit1", r.returncode == 1 and "a-tool: self_test=timeout" in r.stdout)
    r = cli(["--run-self-tests", "--timeout=1", slow]); check("CLI run timeout= form exit1", r.returncode == 1 and "timeout" in r.stdout)
    r = cli([good, "--strict", "--run-self-tests"]); check("CLI strict+run pass exit0", r.returncode == 0)
    r = cli([nomention, "--run-self-tests"]); check("CLI run alone ignores mention flag exit0", r.returncode == 0)
    r = cli([nomention, "--strict", "--run-self-tests"]); check("CLI strict+run mention exit1", r.returncode == 1)
    empty = make(os.path.join(td, "empty"), {})
    check("empty fixture dir exists", os.path.isdir(empty) and m.scan(empty) == [])
    r = cli([empty, "--run-self-tests"]); check("CLI run empty tree exit0 vacuous", r.returncode == 0 and r.stdout == "")
    r = cli([empty, "--strict"]); check("CLI strict empty tree exit0", r.returncode == 0)
    r = cli([empty, "--strict", "--run-self-tests"]); check("CLI strict+run empty tree exit0 vacuous", r.returncode == 0)
    # bad args: exit2 empty stdout
    for args in (["--bogus"], [good, "extra"], ["--timeout"], ["--timeout="], ["--timeout", "0", good], ["--timeout", "-1", good], ["--timeout", "abc", good], ["--strict=x", good], ["--run-self-tests=x", good], ["--strict", "--bogus", good], [os.path.join(td, "no-such-root")], [os.path.join(td, "no-such-root"), "--run-self-tests"]):
        r = cli(args)
        check("bad args %r exit2 empty stdout" % (args,), r.returncode == 2 and r.stdout == "")
check("parse defaults", m.parse([]) == (None, False, False, 120))
check("parse strict", m.parse(["--strict"]) == (None, True, False, 120))
check("parse run+timeout", m.parse(["--run-self-tests", "--timeout", "5"]) == (None, False, True, 5))
check("parse root", m.parse(["some/root"]) == ("some/root", False, False, 120))
check("default root is parent tools dir", m.default_root() == os.path.dirname(HERE))
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all checks passed")
