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
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import space_mcp_config_from_ref as m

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

for bad in ["../bad", "", "   ", "Drifterpixel/my-space", "onlyname", "a/b/c", "a//b", "-bad/name", "bad..name/x", "http://drifterpixel-my-space.hf.space/mcp", "https://drifterpixel-my-space.hf.space/mcp?x=1", "https://drifterpixel-my-space.hf.space/mcp#frag", "https://user:pw@drifterpixel-my-space.hf.space/mcp", "https://drifterpixel-my-space.hf.space:8443/mcp", "https://drifterpixel-my-space.hf.space/other", "https://huggingface.co/spaces/drifterpixel", "https://huggingface.co/spaces/a/b/c", "https://example.com/spaces/a/b", "drifterpixel.hf.space", "a b/c"]:
    check("invalid %r" % bad, raises(lambda b=bad: cfg(b)))
check("invalid transport", raises(lambda: cfg("drifterpixel/my-space", "websocket")))
check("invalid transport empty", raises(lambda: cfg("drifterpixel/my-space", "")))
check("parse rejects unknown", raises(lambda: m.parse_args(["a/b", "--nope"])))
check("parse rejects missing transport value", raises(lambda: m.parse_args(["a/b", "--transport"])))
check("parse rejects two refs", raises(lambda: m.parse_args(["a/b", "c/d"])))
check("parse default transport", m.parse_args(["a/b"]) == ("a/b", "streamable-http"))
check("parse equals transport", m.parse_args(["a/b", "--transport=sse", "--json"]) == ("a/b", "sse"))
check("parse_structured validate", m.parse_structured(["--validate", "f.json", "--json"]) == {"mode": "validate", "file": "f.json", "transport": None})
check("parse_structured validate equals", m.parse_structured(["--validate=f.json"])["file"] == "f.json")
check("parse_args rejects validate", raises(lambda: m.parse_args(["--validate", "f.json"])))
check("parse_structured rejects ref+validate", raises(lambda: m.parse_structured(["a/b", "--validate", "f.json"])))
check("parse_structured rejects transport+validate", raises(lambda: m.parse_structured(["--validate", "f.json", "--transport", "sse"])))
check("parse_structured rejects validate no value", raises(lambda: m.parse_structured(["--validate"])))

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

# --- --validate: library + file cases ---
def vdata(data):
    return m.validate_data(data, "x.json")
check("validate positive streamable", vdata(cfg("drifterpixel/my-space")["config"]) == {"ok": True, "valid": True, "file": "x.json", "servers": ["my-space"], "errors": []})
check("validate positive sse", vdata(cfg("drifterpixel/my-space", "sse")["config"])["valid"] is True)
check("validate positive no transport", vdata({"mcpServers": {"s": {"url": "https://u-s.hf.space/mcp"}}})["valid"] is True)
check("validate positive trailing slash", vdata({"mcpServers": {"s": {"url": "https://u-s.hf.space/sse/", "transport": "sse"}}})["valid"] is True)
check("validate positive multi", vdata({"mcpServers": {"b": {"url": "https://u-b.hf.space/sse", "transport": "sse"}, "a": {"url": "https://u-a.hf.space/mcp", "transport": "streamable-http"}}}) == {"ok": True, "valid": True, "file": "x.json", "servers": ["a", "b"], "errors": []})
check("validate positive extra fields ok", vdata({"other": 1, "mcpServers": {"s": {"url": "https://u-s.hf.space/mcp", "transport": "streamable-http", "headers": {}}}})["valid"] is True)
check("validate sample file", m.validate_file(os.path.join(HERE, "sample_config.json"))["valid"] is True)

def invalid_v(name, data, needle=None):
    res = vdata(data)
    check(name, res["valid"] is False and res["ok"] is False and res["errors"] and (needle is None or any(needle in e for e in res["errors"])))
invalid_v("validate mismatch sse-on-mcp", {"mcpServers": {"s": {"url": "https://u-s.hf.space/mcp", "transport": "sse"}}}, "does not match")
invalid_v("validate mismatch streamable-on-sse", {"mcpServers": {"s": {"url": "https://u-s.hf.space/sse", "transport": "streamable-http"}}}, "does not match")
invalid_v("validate missing mcpServers", {}, "missing mcpServers")
invalid_v("validate mcpServers not object", {"mcpServers": ["s"]}, "mcpServers must be an object")
invalid_v("validate mcpServers empty", {"mcpServers": {}}, "must not be empty")
invalid_v("validate top not object", [1, 2], "top level")
invalid_v("validate entry not object", {"mcpServers": {"s": "https://u-s.hf.space/mcp"}}, "entry must be an object")
invalid_v("validate missing url", {"mcpServers": {"s": {"transport": "sse"}}}, "url")
invalid_v("validate http url", {"mcpServers": {"s": {"url": "http://u-s.hf.space/sse"}}}, "https")
invalid_v("validate non-hf host", {"mcpServers": {"s": {"url": "https://example.com/mcp"}}}, "*.hf.space")
invalid_v("validate bad path", {"mcpServers": {"s": {"url": "https://u-s.hf.space/other"}}}, "/sse or /mcp")
invalid_v("validate root path", {"mcpServers": {"s": {"url": "https://u-s.hf.space/"}}}, "/sse or /mcp")
invalid_v("validate query url", {"mcpServers": {"s": {"url": "https://u-s.hf.space/mcp?x=1"}}}, "query")
invalid_v("validate creds url", {"mcpServers": {"s": {"url": "https://u:p@u-s.hf.space/mcp"}}}, "credentials")
invalid_v("validate bad port", {"mcpServers": {"s": {"url": "https://u-s.hf.space:8443/mcp"}}}, "port")
invalid_v("validate bogus transport", {"mcpServers": {"s": {"url": "https://u-s.hf.space/mcp", "transport": "websocket"}}}, "transport")
invalid_v("validate hf.co url not hf.space", {"mcpServers": {"s": {"url": "https://huggingface.co/spaces/u/s"}}}, "*.hf.space")

with tempfile.TemporaryDirectory() as tmp:
    bad = os.path.join(tmp, "bad.json")
    open(bad, "w", encoding="utf-8").write("{not json")
    res = m.validate_file(bad)
    check("validate bad JSON file", res["valid"] is False and res["servers"] == [] and any("invalid JSON" in e for e in res["errors"]) and res["file"] == bad)
    missing = os.path.join(tmp, "nope.json")
    res = m.validate_file(missing)
    check("validate missing file", res == {"ok": False, "valid": False, "file": missing, "servers": [], "errors": ["file not found: %s" % missing]})
    good = os.path.join(tmp, "good.json")
    json.dump(cfg("drifterpixel/my-space", "sse")["config"], open(good, "w"))
    check("validate good sse file", m.validate_file(good)["valid"] is True)
    mismatch = os.path.join(tmp, "mismatch.json")
    json.dump({"mcpServers": {"s": {"url": "https://u-s.hf.space/mcp", "transport": "sse"}}}, open(mismatch, "w"))
    r = cli(["--validate", mismatch, "--json"])
    o = json.loads(r.stdout) if r.stdout else {}
    check("CLI validate mismatch exit2", r.returncode == 2 and o.get("valid") is False and o.get("ok") is False and o.get("servers") == ["s"] and o.get("file") == mismatch and bool(o.get("errors")))
    r = cli(["--validate", good, "--json"])
    o = json.loads(r.stdout) if r.stdout else {}
    check("CLI validate good exit0", r.returncode == 0 and o == {"ok": True, "valid": True, "file": good, "servers": ["my-space"], "errors": []})
    r = cli(["--validate=" + good])
    check("CLI validate equals exit0", r.returncode == 0 and json.loads(r.stdout)["valid"] is True)
    r = cli(["--validate", bad, "--json"])
    check("CLI validate bad JSON exit2", r.returncode == 2 and json.loads(r.stdout)["valid"] is False and json.loads(r.stdout)["servers"] == [])
    r = cli(["--validate", missing, "--json"])
    o = json.loads(r.stdout) if r.stdout else {}
    check("CLI validate missing exit2", r.returncode == 2 and o.get("valid") is False and o.get("file") == missing and o.get("servers") == [] and bool(o.get("errors")))
    r = cli(["--validate", good, "--json"], stdin="junk\n")
    check("CLI validate stdin not read", r.returncode == 0 and json.loads(r.stdout)["valid"] is True)
    r = cli(["--validate"])
    o = json.loads(r.stdout) if r.stdout else {}
    check("CLI validate no value exit2 envelope", r.returncode == 2 and o.get("valid") is False and o.get("file") == "" and o.get("servers") == [] and bool(o.get("errors")))
    r = cli(["--validate", good, "drifterpixel/my-space", "--json"])
    check("CLI validate+ref exit2", r.returncode == 2 and json.loads(r.stdout)["valid"] is False)
    r = cli(["--validate", good, "--transport", "sse", "--json"])
    check("CLI validate+transport exit2", r.returncode == 2 and json.loads(r.stdout)["valid"] is False)
    r = cli(["--validate", os.path.join(HERE, "sample_config.json"), "--json"])
    check("CLI validate sample exit0", r.returncode == 0 and json.loads(r.stdout)["servers"] == ["my-space"])

if fails:
    print("FAILED: %s" % ", ".join(fails)); sys.exit(1)
print("all checks passed")
