#!/usr/bin/env python3
"""Folder-local self-test for presence-audit. No network (sockets blocked).
Run folder-alone: python3 self_test.py
Asserts: subprocess --self-test exit 0; library and CLI on a temp fixture
give the exact sorted JSON inventory; empty root [] exit 0; missing /
file-as-root exit 2 with empty stdout. Stdlib only; temp files only."""
import json, os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import presence_audit as m

class _Blocked(socket.socket):
    def __init__(self, *a, **k):
        raise RuntimeError("network blocked")
socket.socket = _Blocked
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network blocked"))

fails = []
n = 0
def check(name, cond):
    global n
    n += 1
    print(("ok " if cond else "FAIL ") + "%d. %s" % (n, name))
    if not cond:
        fails.append(name)

SCRIPT = os.path.join(HERE, "presence_audit.py")
def cli(args):
    return subprocess.run([sys.executable, SCRIPT] + args, cwd=HERE, capture_output=True, text=True)

# 1) Built-in --self-test via subprocess must exit 0.
r = cli(["--self-test"])
check("subprocess --self-test exit0", r.returncode == 0 and "all checks passed" in r.stdout)

with tempfile.TemporaryDirectory() as td:
    def folder(name, st=False, rm=False):
        p = os.path.join(td, name)
        os.makedirs(p)
        if st:
            open(os.path.join(p, "self_test.py"), "w").write("x=1\n")
        if rm:
            open(os.path.join(p, "README.md"), "w").write("# x\n")
        return p
    folder("beta", st=True)
    folder("alpha", st=True, rm=True)
    folder("gamma")
    folder("delta", rm=True)
    nested = os.path.join(td, "alpha", "nested")
    os.makedirs(nested)
    open(os.path.join(nested, "self_test.py"), "w").write("x=1\n")
    open(os.path.join(td, "stray.txt"), "w").write("ignore\n")
    expected = [
        {"has_readme": True, "has_self_test": True, "name": "alpha"},
        {"has_readme": False, "has_self_test": True, "name": "beta"},
        {"has_readme": True, "has_self_test": False, "name": "delta"},
        {"has_readme": False, "has_self_test": False, "name": "gamma"},
    ]
    # 2) Library on fixture: exact sorted inventory.
    check("library exact sorted inventory", m.inventory(td) == expected)
    # Library rejects missing root.
    try:
        m.inventory(os.path.join(td, "nope")); lib_missing = False
    except ValueError:
        lib_missing = True
    check("library missing root raises", lib_missing)
    # 3) CLI on fixture: exit 0, exact sorted JSON, keys sorted.
    r = cli(["--root", td])
    parsed = None
    try:
        parsed = json.loads(r.stdout)
    except Exception:
        parsed = None
    check("CLI exact sorted inventory exit0", r.returncode == 0 and r.stderr == "" and parsed == expected)
    check("CLI output is one sorted-json line", r.stdout.strip().startswith('[{"has_readme"') and r.stdout.count("\n") == 1)
    check("CLI equals json.dumps sorted", r.stdout.strip() == json.dumps(expected, sort_keys=True))
    # 4) Empty root: library [] and CLI [] exit 0.
    with tempfile.TemporaryDirectory() as empty:
        check("empty root library []", m.inventory(empty) == [])
        r = cli(["--root=" + empty])
        check("empty root CLI [] exit0", r.returncode == 0 and r.stdout.strip() == "[]" and r.stderr == "")
    # 5) Missing root: exit 2, empty stdout, stderr message.
    r = cli(["--root", os.path.join(td, "nope")])
    check("missing root CLI exit2 empty stdout", r.returncode == 2 and r.stdout == "" and bool(r.stderr.strip()))
    # File-as-root and bad arg likewise exit 2.
    r = cli(["--root", os.path.join(td, "stray.txt")])
    check("file-as-root CLI exit2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = cli(["--bogus"])
    check("bad arg CLI exit2 empty stdout", r.returncode == 2 and r.stdout == "")
    check("default root is parent tools dir", m.default_root() == os.path.dirname(HERE))

if fails:
    print("FAILED: " + ", ".join(fails))
    sys.exit(1)
print("all checks passed")
