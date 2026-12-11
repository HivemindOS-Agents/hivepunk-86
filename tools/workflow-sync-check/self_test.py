#!/usr/bin/env python3
"""Folder-alone self-test for workflow-sync-check. Sockets blocked."""
import os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import workflow_sync_check as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError("network blocked")
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network blocked"))
fails = []; n = 0
def check(name, cond):
    global n; n += 1
    print(("ok " if cond else "FAIL ") + "%d. %s" % (n, name))
    if not cond: fails.append(name)
def cli(args):
    return subprocess.run([sys.executable, os.path.join(HERE, "workflow_sync_check.py")] + args, cwd=HERE, capture_output=True, text=True)

check("embedded valid", m.check_texts(m.WORKFLOW, m.WORKFLOW) == {"source": "match", "dest": "match", "embedded_valid": True})
check("embedded ends newline no tabs", m.WORKFLOW.endswith("\n") and "\t" not in m.WORKFLOW)
check("embedded has strict and loop", "presence_audit.py --strict tools/" in m.WORKFLOW and '(cd "$d" && python3 self_test.py)' in m.WORKFLOW)
check("missing both", m.check_texts(None, None)["source"] == "missing" and m.check_texts(None, None)["dest"] == "missing")
check("mismatch detected", m.check_texts(m.WORKFLOW, m.WORKFLOW + "#x\n")["dest"] == "mismatch")
check("parse defaults", m.parse([]) == (None, None, False))
check("parse sync and paths", m.parse(["--sync", "--source=a", "--dest", "b"]) == ("a", "b", True))
ds, dd = m.default_paths("/repo")
check("default paths", ds == "/repo/tools/presence-audit/presence-audit.yml" and dd == "/repo/.github/workflows/presence-audit.yml")
with tempfile.TemporaryDirectory() as td:
    src = os.path.join(td, "presence-audit.yml")
    dst = os.path.join(td, ".github", "workflows", "presence-audit.yml")
    r = cli(["--source", src, "--dest", dst])
    check("CLI missing exit1", r.returncode == 1 and "source=missing" in r.stdout)
    open(src, "w").write(m.WORKFLOW)
    r = cli(["--source", src, "--dest", dst])
    check("CLI dest missing exit1", r.returncode == 1 and "dest=missing" in r.stdout)
    r = cli(["--sync", "--source", src, "--dest", dst])
    check("CLI sync exit0 exact copy", r.returncode == 0 and open(dst).read() == m.WORKFLOW)
    r = cli(["--source=" + src, "--dest=" + dst])
    check("CLI match exit0", r.returncode == 0 and r.stderr == "" and "source=match dest=match" in r.stdout)
    check("library check_files match", m.check_files(src, dst)["dest"] == "match")
    open(dst, "w").write(m.WORKFLOW.replace("ubuntu-latest", "windows-latest"))
    r = cli(["--source", src, "--dest", dst])
    check("CLI mismatch exit1", r.returncode == 1 and "dest=mismatch" in r.stdout)
    open(src, "w").write("tampered\n")
    os.remove(dst)
    check("library sync refuses tampered source", m.sync(src, dst) is False and not os.path.exists(dst))
    r = cli(["--sync", "--source", src, "--dest", dst])
    check("CLI sync refuses tampered exit1 no dest", r.returncode == 1 and r.stdout == "" and not os.path.exists(dst))
    check("library sync refuses missing source", m.sync(os.path.join(td, "nope"), dst) is False)
for args in (["--bogus"], ["--source"], ["--source="], ["--dest"], ["--sync=x"]):
    r = cli(args)
    check("bad args %r exit2 empty stdout" % (args,), r.returncode == 2 and r.stdout == "")
r = cli(["--source", os.path.join(tempfile.gettempdir(), "definitely-not-a-dir-xyz")])
check("plain mode missing source exit1 not crash", r.returncode == 1)
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all checks passed")
