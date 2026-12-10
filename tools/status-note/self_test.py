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
    def folder(name, contents):
        p = os.path.join(td, name); os.makedirs(p)
        for f, txt in contents.items():
            open(os.path.join(p, f), "w").write(txt)
    # alpha: self_test.py mentioned in README -> not flagged
    folder("alpha", {"README.md": "Run python3 self_test.py\n", "self_test.py": "x\n", "alpha.py": "x\n"})
    # beta: README only, no self_test -> not flagged
    folder("beta", {"README.md": "no tests here\n"})
    # gamma: empty -> not flagged
    folder("gamma", {})
    # delta: self_test.py + README without literal mention -> flagged
    folder("delta", {"README.md": "Run the tests\n", "self_test.py": "x\n"})
    # epsilon: self_test.py, no README at all -> flagged
    folder("epsilon", {"self_test.py": "x\n", "epsilon.py": "x\n"})
    open(os.path.join(td, "stray.txt"), "w").write("ignore\n")
    logp = os.path.join(td, "log.txt")
    log_text = "ok 1. sample\nall checks passed\n"
    open(logp, "w").write(log_text)
    entries = m.scan(td)
    expected = [
        {"name": "alpha", "files": ["README.md", "alpha.py", "self_test.py"], "has_self_test_py": True, "has_readme": True, "readme_mentions_self_test": True, "self_test_not_mentioned_in_readme": False},
        {"name": "beta", "files": ["README.md"], "has_self_test_py": False, "has_readme": True, "readme_mentions_self_test": False, "self_test_not_mentioned_in_readme": False},
        {"name": "delta", "files": ["README.md", "self_test.py"], "has_self_test_py": True, "has_readme": True, "readme_mentions_self_test": False, "self_test_not_mentioned_in_readme": True},
        {"name": "epsilon", "files": ["epsilon.py", "self_test.py"], "has_self_test_py": True, "has_readme": False, "readme_mentions_self_test": False, "self_test_not_mentioned_in_readme": True},
        {"name": "gamma", "files": [], "has_self_test_py": False, "has_readme": False, "readme_mentions_self_test": False, "self_test_not_mentioned_in_readme": False}]
    check("library scan exact sorted incl. readme-mention flags", entries == expected)
    check("library flagged() exact sorted", m.flagged(entries) == ["delta", "epsilon"])
    check("library flagged() sorts reversed input", m.flagged(list(reversed(entries))) == ["delta", "epsilon"])
    check("library flagged empty", m.flagged([]) == [])
    note = m.make_note(td, entries, log_text)
    check("listing before log before summary", note.index("## Exact folder listing") < note.index("## Self-test log") < note.index("## Summary"))
    check("exact listing lines present", "- alpha/: README.md, alpha.py, self_test.py" in note and "- gamma/: (no files)" in note and "- epsilon/: epsilon.py, self_test.py" in note)
    check("verbatim log embedded", log_text.strip() in note)
    check("summary names correct", "with_committed_self_test_py: alpha, delta, epsilon" in note and "without_committed_self_test_py: beta, gamma" in note)
    check("summary flagged exact sorted", "self_test_not_mentioned_in_readme: delta, epsilon" in note)
    check("machine listing is sorted json", json.dumps(expected, sort_keys=True) in note)
    r = cli(["--root", td, "--log", logp])
    check("CLI exact note exit0 (exact sorted output)", r.returncode == 0 and r.stderr == "" and r.stdout == note)
    r = cli(["--root=" + td])
    check("CLI without log has no log section", r.returncode == 0 and "## Self-test log" not in r.stdout)
    check("CLI flagged line exact sorted", "self_test_not_mentioned_in_readme: delta, epsilon" in r.stdout)
    check("CLI machine listing exact sorted json", json.dumps(expected, sort_keys=True) in r.stdout)
    with tempfile.TemporaryDirectory() as empty:
        check("empty root library []", m.scan(empty) == [])
        r = cli(["--root", empty])
        check("empty root CLI exit0 + placeholder", r.returncode == 0 and "(no child folders)" in r.stdout and "total_folders: 0" in r.stdout)
        check("empty root flagged (none)", "self_test_not_mentioned_in_readme: (none)" in r.stdout)
    with tempfile.TemporaryDirectory() as ok_td:
        p = os.path.join(ok_td, "solo"); os.makedirs(p)
        open(os.path.join(p, "README.md"), "w").write("see self_test.py\n")
        open(os.path.join(p, "self_test.py"), "w").write("x\n")
        check("all-mentioned library not flagged", m.flagged(m.scan(ok_td)) == [])
        r = cli(["--root", ok_td])
        check("all-mentioned CLI exit0 flagged (none)", r.returncode == 0 and "self_test_not_mentioned_in_readme: (none)" in r.stdout)
    for args, nm in ((["--root", os.path.join(td, "nope")], "missing root"), (["--root", os.path.join(td, "stray.txt")], "file-as-root"), (["--bogus"], "bad arg"), (["--root"], "--root no value"), (["--log", os.path.join(td, "nope.log"), "--root", td], "missing log")):
        r = cli(args)
        check(nm + " exit2 empty stdout", r.returncode == 2 and r.stdout == "" and bool(r.stderr.strip()))
    check("default root is parent tools dir", m.default_root() == os.path.dirname(HERE))
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all checks passed")
