#!/usr/bin/env python3
"""Folder-local self-test for space-mcp-config-from-ref. No network.
Sockets are blocked in-process; CLI subprocesses run locally.
Run alone from this folder: python3 self_test.py
"""
import json
import os
import socket
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import space_mcp_config_from_ref as m

# Block sockets before any library call under test.
class _Blocked(socket.socket):
    def __init__(self, *a, **k):
        raise RuntimeError("network blocked in self-test")
socket.socket = _Blocked
def _no_conn(*a, **k):
    raise RuntimeError("network blocked in self-test")
socket.create_connection = _no_conn

fails = []
n = 0
def check(name, cond):
    global n; n += 1
    print(("ok " if cond else "FAIL ") + "%d. %s" % (n, name))
    if not cond: fails.append(name)

def raises(fn):
    try: fn()
    except ValueError: return True
    except Exception: return False
    return False

def cfg(ref, transport="streamable-http"):
    return m.build_config(ref, transport)

# Positive: all ref forms, default + both transports
check("bare streamable", cfg("drifterpixel/my-space") == {"ok": True, "config": {"mcpServers": {"my-space": {"url": "https://drifterpixel-my-space.hf.space/mcp", "transport": "streamable-http"}}}})
check("bare sse", cfg("drifterpixel/my-space", "sse")["config"]["mcpServers"]["my-space"]["url"] == "https://drifterpixel-my-space.hf.space/sse")
check("host", cfg("drifterpixel-my-space.hf.space") == cfg("drifterpixel/my-space"))
check("hf.space url root", cfg("https://drifterpixel-my-space.hf.space") == cfg("drifterpixel/my-space"))
check("hf.space url sse path", cfg("https://drifterpixel-my-space.hf.space/sse") == cfg("drifterpixel/my-space"))
check("hf.space url mcp path", cfg("https://drifterpixel-my-space.hf.space/mcp") == cfg("drifterpixel/my-space"))
check("hf.space url port 443", cfg("https://drifterpixel-my-space.hf.space:443/mcp") == cfg("drifterpixel/my-space"))
check("hf.co spaces url", cfg("https://huggingface.co/spaces/drifterpixel/my-space") == cfg("drifterpixel/my-space"))
check("hf.co spaces url slash", cfg("https://huggingface.co/spaces/drifterpixel/my-space/") == cfg("drifterpixel/my-space"))
check("dashed name", cfg("user/a-b-c", "sse")["config"]["mcpServers"]["a-b-c"]["url"] == "https://user-a-b-c.hf.space/sse")
check("sample_config matches bare streamable", json.load(open(os.path.join(HERE, "sample_config.json"))) == cfg("drifterpixel/my-space")["config"])

# Invalid refs / transport
for bad in ["../bad", "", "   ", "Drifterpixel/my-space", "onlyname", "a/b/c", "a//b", "-bad/name", "bad..name/x", "http://drifterpixel-my-space.hf.space/mcp", "https://drifterpixel-my-space.hf.space/mcp?x=1", "https://drifterpixel-my-space.hf.space/mcp#frag", "https://user:pw@drifterpixel-my-space.hf.space/mcp", "https://drifterpixel-my-space.hf.space:8443/mcp", "https://drifterpixel-my-space.hf.space/other", "https://huggingface.co/spaces/drifterpixel", "https://huggingface.co/spaces/a/b/c", "https://example.com/spaces/a/b", "drifterpixel.hf.space", "a b/c"]:
    check("invalid %r" % bad, raises(lambda b=bad: cfg(b)))
check("invalid transport", raises(lambda: cfg("drifterpixel/my-space", "websocket")))
check("invalid transport empty", raises(lambda: cfg("drifterpixel/my-space", "")))
check("parse rejects unknown", raises(lambda: m.parse_args(["a/b", "--nope"])))
check("parse rejects missing transport value", raises(lambda: m.parse_args(["a/b", "--transport"])))
check("parse rejects two refs", raises(lambda: m.parse_args(["a/b", "c/d"])))
check("parse default transport", m.parse_args(["a/b"]) == ("a/b", "streamable-http"))
check("parse equals transport", m.parse_args(["a/b", "--transport=sse", "--json"]) == ("a/b", "sse"))

# CLI subprocess (local only)
def cli(args, stdin=None):
    return subprocess.run([sys.executable, os.path.join(HERE, "space_mcp_config_from_ref.py")] + args, cwd=HERE, input=stdin, capture_output=True, text=True)

r = cli(["drifterpixel/my-space", "--transport", "streamable-http", "--json"])
check("CLI json success exit0", r.returncode == 0 and json.loads(r.stdout) == cfg("drifterpixel/my-space"))
r = cli(["drifterpixel/my-space", "--transport", "sse"])
check("CLI sse exit0", r.returncode == 0 and json.loads(r.stdout)["config"]["mcpServers"]["my-space"]["url"].endswith("/sse"))
r = cli(["https://huggingface.co/spaces/drifterpixel/my-space", "--json"])
check("CLI hf.co url exit0", r.returncode == 0 and json.loads(r.stdout)["ok"] is True)
r = cli(["../bad", "--json"])
obj = json.loads(r.stdout) if r.stdout else {}
check("CLI invalid exit2 envelope", r.returncode == 2 and obj.get("ok") is False and isinstance(obj.get("error"), str) and obj["error"])
r = cli(["drifterpixel/my-space", "--transport", "bogus", "--json"])
check("CLI bad transport exit2", r.returncode == 2 and json.loads(r.stdout)["ok"] is False)
r = cli(["--json"])
check("CLI missing ref exit2", r.returncode == 2 and json.loads(r.stdout)["ok"] is False)
r = cli(["drifterpixel/my-space", "--json"], stdin="https://example.com\n")
check("CLI stdin not read", r.returncode == 0 and json.loads(r.stdout) == cfg("drifterpixel/my-space"))
r = cli(["drifterpixel/my-space", "extra", "--json"])
check("CLI extra positional exit2", r.returncode == 2 and json.loads(r.stdout)["ok"] is False)

if fails:
    print("FAILED: %s" % ", ".join(fails)); sys.exit(1)
print("all checks passed")
