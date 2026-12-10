#!/usr/bin/env python3
"""Folder-local self-test for status-note. Sockets blocked, temp only.
Run folder-alone: python3 self_test.py"""
import json, os, socket, subprocess, sys, tempfile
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
SCRIPT = os.path.join(HERE, "status_note.py")
def cli(args):
    return subprocess.run([sys.executable, SCRIPT] + args, cwd=HERE, capture_output=True, text=True)
with tempfile.TemporaryDirectory() as td:
    def folder(name, files):
        p = os.path.join(td, name); os.makedirs(p)
        for f in files: open(os.path.join(p, f), "w").write("x\n")
    folder("beta", ["README.md"])
    folder("alpha", ["README.md", "self_test.py", "alpha.py"])
    folder("gamma", [])
    open(os.path.join(td, "stray.txt"), "w").write("ignore\n")
    logp = os.path.join(td, "log.txt")
    log_text = "ok 1. sample\nall checks passed\n"
    open(logp, "w").write(log_text)
    entries = m.scan(td)
    expected = [
        {"name": "alpha", "files": ["README.md", "alpha.py", "self_test.py"], "has_self_test_py": True},
        {"name": "beta", "files": ["README.md"], "has_self_test_py": False},
        {"name": "gamma", "files": [], "has_self_test_py": False}]
    check("library scan exact sorted", entries == expected)
    note = m.make_note(td, entries, log_text)
    check("listing before log before summary", note.index("## Exact folder listing") < note.index("## Self-test log") < note.index("## Summary"))
    check("exact listing lines present", "- alpha/: README.md, alpha.py, self_test.py" in note and "- gamma/: (no files)" in note)
    check("verbatim log embedded", log_text.strip() in note)
    check("summary names correct", "with_committed_self_test_py: alpha" in note and "without_committed_self_test_py: beta, gamma" in note)
    check("machine listing is sorted json", json.dumps(expected, sort_keys=True) in note)
    r = cli(["--root", td, "--log", logp])
    check("CLI exact note exit0", r.returncode == 0 and r.stderr == "" and r.stdout == note)
    r = cli(["--root=" + td])
    check("CLI without log has no log section", r.returncode == 0 and "## Self-test log" not in r.stdout)
    with tempfile.TemporaryDirectory() as empty:
        check("empty root library []", m.scan(empty) == [])
        r = cli(["--root", empty])
        check("empty root CLI exit0 + placeholder", r.returncode == 0 and "(no child folders)" in r.stdout and "total_folders: 0" in r.stdout)
    for args, nm in ((["--root", os.path.join(td, "nope")], "missing root"), (["--root", os.path.join(td, "stray.txt")], "file-as-root"), (["--bogus"], "bad arg"), (["--root"], "--root no value"), (["--log", os.path.join(td, "nope.log"), "--root", td], "missing log")):
        r = cli(args)
        check(nm + " exit2 empty stdout", r.returncode == 2 and r.stdout == "" and bool(r.stderr.strip()))
    check("default root is parent tools dir", m.default_root() == os.path.dirname(HERE))
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all checks passed")
