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
    def folder(name, contents, base=None):
        p = os.path.join(base or td, name); os.makedirs(p)
        for f, txt in contents.items():
            open(os.path.join(p, f), "w").write(txt)
    folder("alpha", {"README.md": "Run python3 self_test.py\n", "self_test.py": "x\n", "alpha.py": "x\n"})
    folder("beta", {"README.md": "no tests here\n"})
    folder("gamma", {})
    folder("delta", {"README.md": "Run the tests\n", "self_test.py": "x\n"})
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
    # Strict library: beta/gamma lack self_test.py; delta/epsilon fail mention.
    check("library strict_failures exact sorted", m.strict_failures(entries) == ["beta", "delta", "epsilon", "gamma"])
    check("library strict_failures sorts reversed input", m.strict_failures(list(reversed(entries))) == ["beta", "delta", "epsilon", "gamma"])
    check("library strict_audit alias exact", m.strict_audit(entries) == ["beta", "delta", "epsilon", "gamma"])
    check("library strict_ok mixed False", m.strict_ok(entries) is False)
    check("library strict_failures empty []", m.strict_failures([]) == [])
    check("library strict_ok empty True", m.strict_ok([]) is True)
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
    # Strict CLI on mixed tree: note still printed exactly, exit 1.
    r_strict = cli(["--root", td, "--strict"])
    check("CLI strict mixed exit1 exact note", r_strict.returncode == 1 and r_strict.stderr == "" and r_strict.stdout == m.make_note(td, entries))
    r_strict_eq = cli(["--strict", "--root=" + td])
    check("CLI strict before --root= exit1 exact note", r_strict_eq.returncode == 1 and r_strict_eq.stdout == r_strict.stdout)
    r_strict_log = cli(["--root", td, "--log", logp, "--strict"])
    check("CLI strict mixed with log exit1 exact note", r_strict_log.returncode == 1 and r_strict_log.stdout == note)
    r = cli(["--root", td])
    check("CLI non-strict mixed still exit0", r.returncode == 0)
    # Strict pass fixture: every folder has self_test.py mentioned in README.
    with tempfile.TemporaryDirectory() as ok_td:
        folder("solo", {"README.md": "see self_test.py\n", "self_test.py": "x\n"}, base=ok_td)
        folder("duo", {"README.md": "Run python3 self_test.py\n", "self_test.py": "x\n", "duo.py": "x\n"}, base=ok_td)
        ok_entries = m.scan(ok_td)
        check("strict pass library failures []", m.strict_failures(ok_entries) == [])
        check("strict pass library ok True", m.strict_ok(ok_entries) is True)
        r = cli(["--root", ok_td, "--strict"])
        check("strict pass CLI exit0 exact note", r.returncode == 0 and r.stderr == "" and r.stdout == m.make_note(ok_td, ok_entries))
        check("strict pass CLI flagged (none)", "self_test_not_mentioned_in_readme: (none)" in r.stdout)
    # Strict fail by missing self_test.py only.
    with tempfile.TemporaryDirectory() as miss_td:
        folder("good", {"README.md": "self_test.py\n", "self_test.py": "x\n"}, base=miss_td)
        folder("missing", {"README.md": "nothing\n"}, base=miss_td)
        check("strict missing-only library exact", m.strict_failures(m.scan(miss_td)) == ["missing"])
        r = cli(["--root", miss_td, "--strict"])
        check("strict missing-only CLI exit1", r.returncode == 1 and "- missing/:" in r.stdout)
    # Strict fail by README mention only (self_test.py present).
    with tempfile.TemporaryDirectory() as ment_td:
        folder("good", {"README.md": "self_test.py\n", "self_test.py": "x\n"}, base=ment_td)
        folder("unmentioned", {"README.md": "tests exist\n", "self_test.py": "x\n"}, base=ment_td)
        folder("noreadme", {"self_test.py": "x\n"}, base=ment_td)
        mentioned_entries = m.scan(ment_td)
        check("strict mention-only library exact sorted", m.strict_failures(mentioned_entries) == ["noreadme", "unmentioned"])
        check("strict mention-only flagged exact", m.flagged(mentioned_entries) == ["noreadme", "unmentioned"])
        r = cli(["--root", ment_td, "--strict"])
        check("strict mention-only CLI exit1 exact note", r.returncode == 1 and r.stderr == "" and r.stdout == m.make_note(ment_td, mentioned_entries))
        r = cli(["--root", ment_td])
        check("non-strict mention-only CLI exit0", r.returncode == 0)
    with tempfile.TemporaryDirectory() as empty:
        check("empty root library []", m.scan(empty) == [])
        check("empty root strict_ok True", m.strict_ok(m.scan(empty)) is True)
        r = cli(["--root", empty])
        check("empty root CLI exit0 + placeholder", r.returncode == 0 and "(no child folders)" in r.stdout and "total_folders: 0" in r.stdout)
        check("empty root flagged (none)", "self_test_not_mentioned_in_readme: (none)" in r.stdout)
        r = cli(["--root", empty, "--strict"])
        check("empty root strict CLI exit0", r.returncode == 0 and "total_folders: 0" in r.stdout)
    for args, nm in ((["--root", os.path.join(td, "nope")], "missing root"), (["--root", os.path.join(td, "stray.txt")], "file-as-root"), (["--bogus"], "bad arg"), (["--root"], "--root no value"), (["--log", os.path.join(td, "nope.log"), "--root", td], "missing log"), (["--strict=x"], "--strict=value"), (["--strict", "--bogus"], "strict plus bad arg"), (["--root", os.path.join(td, "nope"), "--strict"], "strict missing root")):
        r = cli(args)
        check(nm + " exit2 empty stdout", r.returncode == 2 and r.stdout == "" and bool(r.stderr.strip()))
    check("parse strict default False", m.parse([]) == (None, None, False))
    check("parse strict True", m.parse(["--strict"])[2] is True)
    check("default root is parent tools dir", m.default_root() == os.path.dirname(HERE))
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all checks passed")
