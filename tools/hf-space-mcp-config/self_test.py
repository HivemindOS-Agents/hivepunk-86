#!/usr/bin/env python3
"""Folder-local self-test for hf-space-mcp-config. No network.

Run alone from this folder: python3 self_test.py
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hf_space_mcp_config as cfg
import validate_config as vc

fails = []
n = 0


def check(name, cond):
    global n
    n += 1
    if cond:
        print("ok %d. %s" % (n, name))
    else:
        print("FAIL %d. %s" % (n, name))
        fails.append(name)


def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def cli(args, stdin=None):
    return subprocess.run([sys.executable, os.path.join(HERE, "hf_space_mcp_config.py")] + args,
                          cwd=HERE, input=stdin, capture_output=True, text=True)


def vcli(args, stdin=None):
    return subprocess.run([sys.executable, os.path.join(HERE, "validate_config.py")] + args,
                          cwd=HERE, input=stdin, capture_output=True, text=True)


def loads(text):
    try:
        return json.loads(text)
    except ValueError:
        return None


check("validate space ok", cfg.validate_space_id("drifterpixel/my-space") == ("drifterpixel", "my-space"))
check("validate rejects empty", raises(lambda: cfg.validate_space_id("")))
check("validate rejects no slash", raises(lambda: cfg.validate_space_id("noslash")))
check("validate rejects three parts", raises(lambda: cfg.validate_space_id("a/b/c")))
check("validate rejects uppercase", raises(lambda: cfg.validate_space_id("Owner/Name")))
check("validate rejects spaces", raises(lambda: cfg.validate_space_id("a/b c")))
check("validate rejects non-str", raises(lambda: cfg.validate_space_id(None)))
check("host builds", cfg.space_host("drifterpixel/my-space") == "https://drifterpixel-my-space.hf.space")
check("host dots become dashes", cfg.space_host("o/a.b") == "https://o-a-b.hf.space")
check("sse url", cfg.space_url("o/s", "sse") == "https://o-s.hf.space/sse")
check("http url", cfg.space_url("o/s", "streamable-http") == "https://o-s.hf.space/mcp")
check("url rejects transport", raises(lambda: cfg.space_url("o/s", "stdio")))
check("timeout rejects zero", raises(lambda: cfg.validate_timeout(0)))
check("timeout rejects bool", raises(lambda: cfg.validate_timeout(True)))
check("timeout rejects text", raises(lambda: cfg.validate_timeout("5")))

built = cfg.build_config("drifterpixel/my-space", transport="sse")
check("build default name", list(built["mcpServers"].keys()) == ["my-space"] and built["mcpServers"]["my-space"]["url"].endswith("/sse"))
built2 = cfg.build_config("o/s", transport="streamable-http", name="custom", timeout=5)
check("build custom", built2["mcpServers"]["custom"]["transport"] == "streamable-http" and built2["mcpServers"]["custom"]["timeout"] == 5.0)
check("build rejects bad transport", raises(lambda: cfg.build_config("o/s", transport="stdio")))
check("build rejects empty name", raises(lambda: cfg.build_config("o/s", name="")))
check("validate_config passes built", cfg.validate_config(built) is True)
check("validate rejects empty", raises(lambda: cfg.validate_config({})))
check("validate rejects empty servers", raises(lambda: cfg.validate_config({"mcpServers": {}})))
check("validate rejects http url", raises(lambda: cfg.validate_config({"mcpServers": {"s": {"url": "http://x/sse", "transport": "sse"}}})))
check("validate rejects bad transport", raises(lambda: cfg.validate_config({"mcpServers": {"s": {"url": "https://x/sse", "transport": "stdio"}}})))
check("validate rejects bad timeout", raises(lambda: cfg.validate_config({"mcpServers": {"s": {"url": "https://x/sse", "transport": "sse", "timeout": 0}}})))

check("parse generate", cfg.parse_args(["--space", "o/s"]) == ("generate", "o/s", "sse", None, 30))
check("parse equals", cfg.parse_args(["--space=o/s", "--transport=streamable-http"])[2] == "streamable-http")
check("parse validate", cfg.parse_args(["validate", "f.json"]) == ("validate", "f.json", False))
check("parse validate --json before file", cfg.parse_args(["validate", "--json", "f.json"]) == ("validate", "f.json", True))
check("parse validate --json after file", cfg.parse_args(["validate", "f.json", "--json"]) == ("validate", "f.json", True))
check("parse rejects missing space", raises(lambda: cfg.parse_args([])))
check("parse rejects unknown", raises(lambda: cfg.parse_args(["--nope", "--space", "o/s"])))
check("parse rejects missing value", raises(lambda: cfg.parse_args(["--space"])))
check("parse validate rejects extra", raises(lambda: cfg.parse_args(["validate", "a", "b"])))
check("parse validate rejects extra with --json", raises(lambda: cfg.parse_args(["validate", "--json", "a", "b"])))

# --- validate_config.py / examples/sample_config.json (offline only) ---
example_path = os.path.join(HERE, "examples", "sample_config.json")
check("examples/sample_config.json exists", os.path.isfile(example_path))
with open(example_path, encoding="utf-8") as fh:
    example_cfg = json.load(fh)
check("example is streamable-http /mcp", example_cfg["mcpServers"]["my-space"]["transport"] == "streamable-http" and example_cfg["mcpServers"]["my-space"]["url"].endswith("/mcp"))
check("validator passes example", vc.validate_obj(example_cfg) == [])
check("validator passes built sse", vc.validate_obj(built) == [])
check("validator passes built streamable-http", vc.validate_obj(built2) == [])
check("validator rejects sse with /mcp", bool(vc.validate_obj({"mcpServers": {"s": {"url": "https://o-s.hf.space/mcp", "transport": "sse"}}})))
check("validator rejects streamable-http with /sse", bool(vc.validate_obj({"mcpServers": {"s": {"url": "https://o-s.hf.space/sse", "transport": "streamable-http"}}})))
check("validator rejects non-hf.space host", bool(vc.validate_obj({"mcpServers": {"s": {"url": "https://example.com/sse", "transport": "sse"}}})))
check("validator rejects empty config", bool(vc.validate_obj({})))
check("validator rejects bad timeout", bool(vc.validate_obj({"mcpServers": {"s": {"url": "https://o-s.hf.space/sse", "transport": "sse", "timeout": -1}}})))
check("validator rejects query in url", bool(vc.validate_obj({"mcpServers": {"s": {"url": "https://o-s.hf.space/sse?x=1", "transport": "sse"}}})))
r = vcli([example_path])
check("validator CLI example ok", r.returncode == 0 and json.loads(r.stdout) == {"valid": True})
r = vcli([])
check("validator CLI no args exits 2", r.returncode == 2 and r.stdout == "")
r = vcli([example_path], stdin="https://example.com\n")
check("validator CLI stdin not read", r.returncode == 0)

# --- --json mode: validate_config.py (stable schema, exit codes unchanged) ---
r = vcli(["--json", example_path])
obj = loads(r.stdout)
check("validator --json positive exits 0 stderr empty", r.returncode == 0 and r.stderr == "")
check("validator --json positive schema", obj == {"valid": True, "file": example_path, "servers": ["my-space"], "errors": []})
check("validator --json single line", r.stdout.count(chr(10)) == 1)
r = vcli([example_path, "--json"])
check("validator --json after file same result", r.returncode == 0 and loads(r.stdout) == {"valid": True, "file": example_path, "servers": ["my-space"], "errors": []})
r = vcli(["--json"])
obj = loads(r.stdout)
check("validator --json no args exits 2 schema", r.returncode == 2 and r.stderr == "" and obj is not None and obj["valid"] is False and obj["file"] is None and obj["servers"] == [] and bool(obj["errors"]))

with tempfile.TemporaryDirectory() as tmp:
    sample = os.path.join(HERE, "sample_config.json")
    with open(sample, encoding="utf-8") as fh:
        sample_cfg = json.load(fh)
    check("sample_config validates", cfg.validate_config(sample_cfg) is True)
    check("validator passes sample_config.json", vc.validate_obj(sample_cfg) == [])
    path = os.path.join(tmp, "cfg.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(built, fh)
    r = cli(["validate", path])
    check("CLI validate ok", r.returncode == 0 and json.loads(r.stdout) == {"valid": True})
    # hf_space_mcp_config.py validate --json
    r = cli(["validate", "--json", path])
    check("base CLI validate --json positive", r.returncode == 0 and r.stderr == "" and loads(r.stdout) == {"valid": True, "file": path, "servers": ["my-space"], "errors": []})
    r = cli(["validate", path, "--json"])
    check("base CLI validate --json after file", r.returncode == 0 and loads(r.stdout)["valid"] is True)
    r = cli(["validate", "--json"])
    obj = loads(r.stdout)
    check("base CLI validate --json no file exits 2", r.returncode == 2 and r.stderr == "" and obj is not None and obj["valid"] is False and obj["file"] is None and bool(obj["errors"]))
    bad = os.path.join(tmp, "bad.json")
    with open(bad, "w", encoding="utf-8") as fh:
        json.dump({"mcpServers": {"s": {"url": "https://o-s.hf.space/mcp", "transport": "sse"}}}, fh)
    r = vcli([bad])
    check("validator CLI mismatch exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    # transport-mismatch in --json mode: machine-readable failure, exit still 2
    r = vcli(["--json", bad])
    obj = loads(r.stdout)
    check("validator --json transport-mismatch exits 2", r.returncode == 2 and r.stderr == "")
    check("validator --json transport-mismatch schema", obj is not None and obj["valid"] is False and obj["file"] == bad and obj["servers"] == ["s"] and any("transport" in e and "/sse" in e for e in obj["errors"]))
    r = vcli([bad, "--json"])
    check("validator --json mismatch after file", r.returncode == 2 and loads(r.stdout)["valid"] is False)
    # reverse mismatch: streamable-http with /sse
    bad2 = os.path.join(tmp, "bad2.json")
    with open(bad2, "w", encoding="utf-8") as fh:
        json.dump({"mcpServers": {"s": {"url": "https://o-s.hf.space/sse", "transport": "streamable-http"}}}, fh)
    r = vcli(["--json", bad2])
    obj = loads(r.stdout)
    check("validator --json reverse mismatch exits 2", r.returncode == 2 and obj is not None and obj["valid"] is False and any("/mcp" in e for e in obj["errors"]))
    # base CLI --json on a config its (looser) checks reject
    r = cli(["validate", "--json", bad2])
    check("base CLI validate --json accepts its looser shape", r.returncode == 0 and loads(r.stdout)["valid"] is True)
    badjson = os.path.join(tmp, "badjson.json")
    with open(badjson, "w", encoding="utf-8") as fh:
        fh.write("not json")
    r = vcli([badjson])
    check("validator CLI bad JSON exits 2", r.returncode == 2 and r.stdout == "")
    r = vcli(["--json", badjson])
    obj = loads(r.stdout)
    check("validator --json bad JSON exits 2 schema", r.returncode == 2 and r.stderr == "" and obj is not None and obj["valid"] is False and obj["file"] == badjson and obj["servers"] == [] and bool(obj["errors"]))
    r = cli(["--space", "drifterpixel/my-space", "--transport", "streamable-http"])
    check("CLI generate", r.returncode == 0 and cfg.validate_config(json.loads(r.stdout)) is True)
    r = cli(["--space", "Bad/Name"])
    check("CLI bad space exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = cli([])
    check("CLI no args exits 2", r.returncode == 2 and r.stdout == "")
    r = cli(["--space", "o/s"], stdin="https://example.com\n")
    check("CLI stdin not read", r.returncode == 0 and "o-s.hf.space" in r.stdout)
    r = cli(["validate", os.path.join(tmp, "missing.json")])
    check("CLI validate missing exits 2", r.returncode == 2 and r.stdout == "")
    missing = os.path.join(tmp, "missing.json")
    r = vcli([missing])
    check("validator CLI missing exits 2", r.returncode == 2 and r.stdout == "")
    r = vcli(["--json", missing])
    obj = loads(r.stdout)
    check("validator --json missing exits 2 schema", r.returncode == 2 and r.stderr == "" and obj is not None and obj["valid"] is False and obj["file"] == missing and bool(obj["errors"]))
    r = cli(["validate", "--json", missing])
    obj = loads(r.stdout)
    check("base CLI validate --json missing exits 2 schema", r.returncode == 2 and r.stderr == "" and obj is not None and obj["valid"] is False and obj["file"] == missing and bool(obj["errors"]))
    r = vcli(["--json", example_path], stdin="x\n")
    check("validator --json stdin not read", r.returncode == 0 and loads(r.stdout)["valid"] is True)
    check("no writes in tool folder", "cfg.json" not in os.listdir(HERE) and "bad.json" not in os.listdir(HERE))

if fails:
    print("FAILED: %s" % ", ".join(fails))
    sys.exit(1)
print("all checks passed")
