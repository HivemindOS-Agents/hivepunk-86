#!/usr/bin/env python3
"""Folder-alone self-test for workflow-sync-check. Sockets blocked, temp fixtures only."""
import json, os, socket, subprocess, sys, tempfile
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
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f: f.write(text)
def jload(r):
    try: return json.loads(r.stdout)
    except Exception: return None
# library: embedded + check_texts
check("embedded valid", m.check_texts(m.WORKFLOW, m.WORKFLOW)["embedded_valid"] is True)
check("check match", m.check_texts(m.WORKFLOW, m.WORKFLOW) == {"source": "match", "dest": "match", "embedded_valid": True})
check("check mismatch", m.check_texts("x", m.WORKFLOW)["source"] == "mismatch")
check("check missing", m.check_texts(None, None)["source"] == "missing" and m.check_texts(None, None)["dest"] == "missing")
check("parse defaults quiet False", m.parse([]) == (None, None, False, False, False))
check("parse quiet", m.parse(["--quiet", "--json"]) == (None, None, False, True, True))
with tempfile.TemporaryDirectory() as td:
    src = os.path.join(td, "src.yml"); dst = os.path.join(td, "out", "dst.yml")
    write(src, m.WORKFLOW); write(dst, m.WORKFLOW)
    r = cli(["--source", src, "--dest", dst]); check("plain match exit0", r.returncode == 0 and "source=match" in r.stdout)
    r = cli(["--source", src, "--dest", dst, "--json"]); p = jload(r); check("json match exit0 parse", r.returncode == 0 and p and p["ok"] is True and p["source"] == "match" and p["dest"] == "match")
    r = cli(["--source", src, "--dest", dst, "--quiet"]); check("quiet plain success silent exit0", r.returncode == 0 and r.stdout == "")
    r = cli(["--source", src, "--dest", dst, "--quiet", "--json"]); check("quiet json success silent exit0", r.returncode == 0 and r.stdout == "")
    # mismatch
    write(dst, "tampered\n")
    r = cli(["--source", src, "--dest", dst]); check("plain mismatch exit1", r.returncode == 1 and "dest=mismatch" in r.stdout)
    r = cli(["--source", src, "--dest", dst, "--json"]); p = jload(r); check("json mismatch exit1 parse", r.returncode == 1 and p and p["ok"] is False and p["dest"] == "mismatch")
    r = cli(["--source", src, "--dest", dst, "--quiet"]); check("quiet plain failure still prints exit1", r.returncode == 1 and "dest=mismatch" in r.stdout)
    r = cli(["--source", src, "--dest", dst, "--quiet", "--json"]); p = jload(r); check("quiet json failure still prints exit1", r.returncode == 1 and p and p["ok"] is False)
    # missing
    missing = os.path.join(td, "nope.yml")
    r = cli(["--source", missing, "--dest", dst]); check("plain missing exit1 not crash", r.returncode == 1 and "source=missing" in r.stdout)
    r = cli(["--source", missing, "--dest", dst, "--json"]); p = jload(r); check("json missing exit1 parse", r.returncode == 1 and p and p["source"] == "missing")
    r = cli(["--source", missing, "--dest", dst, "--quiet"]); check("quiet missing still prints exit1", r.returncode == 1 and "source=missing" in r.stdout)
    # sync success
    dst2 = os.path.join(td, "new", "dst.yml")
    r = cli(["--source", src, "--dest", dst2, "--sync"]); check("sync plain exit0 writes", r.returncode == 0 and open(dst2).read() == m.WORKFLOW and "synced" in r.stdout)
    dst3 = os.path.join(td, "new3", "dst.yml")
    r = cli(["--source", src, "--dest", dst3, "--sync", "--json"]); p = jload(r); check("sync json exit0 parse", r.returncode == 0 and p and p["synced"] is True and open(dst3).read() == m.WORKFLOW)
    dst4 = os.path.join(td, "new4", "dst.yml")
    r = cli(["--source", src, "--dest", dst4, "--sync", "--quiet", "--json"]); check("sync quiet json silent exit0 writes", r.returncode == 0 and r.stdout == "" and open(dst4).read() == m.WORKFLOW)
    # sync refusal: tampered source, plain/json/quiet
    badsrc = os.path.join(td, "bad.yml"); write(badsrc, "evil\n")
    for extra in ([], ["--json"], ["--quiet"], ["--quiet", "--json"]):
        dstx = os.path.join(td, "refused.yml")
        if os.path.exists(dstx): os.remove(dstx)
        r = cli(["--source", badsrc, "--dest", dstx, "--sync"] + extra)
        check("sync refusal %r exit1 empty stdout no dest" % (extra,), r.returncode == 1 and r.stdout == "" and not os.path.exists(dstx))
    # bad args: exit2 empty stdout, incl. --quiet=x and --json with quiet
    for args in (["--bogus"], ["--source"], ["--source="], ["--dest"], ["--dest="], ["--sync=x"], ["--json=x"], ["--quiet=x"], ["--quiet", "--bogus"], ["--json", "--bogus"], ["extra"]):
        r = cli(args)
        check("bad args %r exit2 empty stdout" % (args,), r.returncode == 2 and r.stdout == "")
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all checks passed")
