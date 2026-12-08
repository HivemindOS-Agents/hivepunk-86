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
check("parse validate", cfg.parse_args(["validate", "f.json"]) == ("validate", "f.json"))
check("parse rejects missing space", raises(lambda: cfg.parse_args([])))
check("parse rejects unknown", raises(lambda: cfg.parse_args(["--nope", "--space", "o/s"])))
check("parse rejects missing value", raises(lambda: cfg.parse_args(["--space"])))
check("parse validate rejects extra", raises(lambda: cfg.parse_args(["validate", "a", "b"])))

with tempfile.TemporaryDirectory() as tmp:
    sample = os.path.join(HERE, "sample_config.json")
    with open(sample, encoding="utf-8") as fh:
        sample_cfg = json.load(fh)
    check("sample_config validates", cfg.validate_config(sample_cfg) is True)
    path = os.path.join(tmp, "cfg.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(built, fh)
    r = cli(["validate", path])
    check("CLI validate ok", r.returncode == 0 and json.loads(r.stdout) == {"valid": True})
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
    check("no writes in tool folder", "cfg.json" not in os.listdir(HERE))

if fails:
    print("FAILED: %s" % ", ".join(fails))
    sys.exit(1)
print("all checks passed")
