#!/usr/bin/env python3
"""Folder-local self-test for presence-audit. No network (sockets blocked).
Run folder-alone: python3 self_test.py
Asserts: subprocess --self-test exit 0; library and CLI exact sorted
inventory; --summary (library+CLI) exact sorted JSON; --strict exit 1
when a folder lacks self_test.py and exit 0 when all have it (alone and
with --summary, incl. empty root); empty root [] exit 0; missing /
file-as-root / bad-arg exit 2 with empty stdout. Stdlib/temp only."""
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
def parsed(r):
    try:
        return json.loads(r.stdout)
    except Exception:
        return None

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
    exp_sum = {"total": 4, "with_self_test": 2, "missing_self_test": ["delta", "gamma"], "missing_readme": ["beta", "gamma"]}
    check("library exact sorted inventory", m.inventory(td) == expected)
    try:
        m.inventory(os.path.join(td, "nope")); lib_missing = False
    except ValueError:
        lib_missing = True
    check("library missing root raises", lib_missing)
    r = cli(["--root", td])
    check("CLI exact sorted inventory exit0", r.returncode == 0 and r.stderr == "" and parsed(r) == expected)
    check("CLI output is one sorted-json line", r.stdout.strip().startswith('[{"has_readme"') and r.stdout.count("\n") == 1)
    check("CLI equals json.dumps sorted", r.stdout.strip() == json.dumps(expected, sort_keys=True))
    # --summary: library and CLI
    check("library summarize exact", m.summarize(m.inventory(td)) == exp_sum)
    check("library summarize empty", m.summarize([]) == {"total": 0, "with_self_test": 0, "missing_self_test": [], "missing_readme": []})
    check("library summarize sorts names", m.summarize(list(reversed(expected))) == exp_sum)
    r = cli(["--root", td, "--summary"])
    check("CLI --summary exact exit0", r.returncode == 0 and r.stderr == "" and parsed(r) == exp_sum)
    check("CLI --summary sorted-json line", r.stdout.strip() == json.dumps(exp_sum, sort_keys=True) and r.stdout.count("\n") == 1)
    # --strict on fixture with missing self-tests: exit 1, output preserved
    r = cli(["--root", td, "--strict"])
    check("CLI --strict missing exit1 default output", r.returncode == 1 and r.stderr == "" and parsed(r) == expected)
    r = cli(["--root", td, "--summary", "--strict"])
    check("CLI --summary --strict missing exit1 summary output", r.returncode == 1 and parsed(r) == exp_sum)
    r = cli(["--strict", "--summary", "--root", td])
    check("CLI flags order-independent --strict --summary", r.returncode == 1 and parsed(r) == exp_sum)
    # --strict when every folder has self_test.py (README gap irrelevant): exit 0
    with tempfile.TemporaryDirectory() as alltd:
        for nm, rm in (("a", True), ("b", False)):
            p = os.path.join(alltd, nm); os.makedirs(p)
            open(os.path.join(p, "self_test.py"), "w").write("x=1\n")
            if rm: open(os.path.join(p, "README.md"), "w").write("# x\n")
        exp_all = {"total": 2, "with_self_test": 2, "missing_self_test": [], "missing_readme": ["b"]}
        r = cli(["--root", alltd, "--strict"])
        check("CLI --strict all-have exit0 default output", r.returncode == 0 and parsed(r) == m.inventory(alltd))
        r = cli(["--root", alltd, "--summary", "--strict"])
        check("CLI --summary --strict all-have exit0", r.returncode == 0 and parsed(r) == exp_all)
        check("library summarize all-have", m.summarize(m.inventory(alltd)) == exp_all)
        r = cli(["--root", alltd, "--summary"])
        check("CLI --summary all-have exit0", r.returncode == 0 and parsed(r) == exp_all)
    with tempfile.TemporaryDirectory() as empty:
        check("empty root library []", m.inventory(empty) == [])
        r = cli(["--root=" + empty])
        check("empty root CLI [] exit0", r.returncode == 0 and r.stdout.strip() == "[]" and r.stderr == "")
        r = cli(["--root", empty, "--summary"])
        check("empty root --summary exit0", r.returncode == 0 and parsed(r) == {"total": 0, "with_self_test": 0, "missing_self_test": [], "missing_readme": []})
        r = cli(["--root", empty, "--summary", "--strict"])
        check("empty root --summary --strict exit0", r.returncode == 0 and parsed(r)["total"] == 0)
        r = cli(["--root", empty, "--strict"])
        check("empty root --strict exit0 []", r.returncode == 0 and r.stdout.strip() == "[]")
    r = cli(["--root", os.path.join(td, "nope")])
    check("missing root CLI exit2 empty stdout", r.returncode == 2 and r.stdout == "" and bool(r.stderr.strip()))
    r = cli(["--root", os.path.join(td, "nope"), "--summary", "--strict"])
    check("missing root --summary --strict exit2 (not 1) empty stdout", r.returncode == 2 and r.stdout == "")
    r = cli(["--root", os.path.join(td, "stray.txt")])
    check("file-as-root CLI exit2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = cli(["--bogus"])
    check("bad arg CLI exit2 empty stdout", r.returncode == 2 and r.stdout == "")
    for args in (["--summary=x"], ["--strict=x"], ["--summary", "--bogus"], ["--self-test", "--summary"], ["--self-test", "--strict"], ["--self-test", "--root", td]):
        r = cli(args)
        check("bad combo %s exit2 empty stdout" % " ".join(args), r.returncode == 2 and r.stdout == "")
    check("default root is parent tools dir", m.default_root() == os.path.dirname(HERE))

if fails:
    print("FAILED: " + ", ".join(fails))
    sys.exit(1)
print("all checks passed")
