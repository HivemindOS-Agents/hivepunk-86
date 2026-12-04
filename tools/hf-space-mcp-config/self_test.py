#!/usr/bin/env python3
"""Self-test for hf_space_mcp_config. Run: python3 self_test.py; echo EXIT=$?"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import hf_space_mcp_config as hf

failures = []


def check(name, cond, detail=""):
    if cond:
        print("ok   " + name)
    else:
        line = "FAIL " + name + ((" -- " + detail) if detail else "")
        failures.append(line)
        print(line)


def run_cli(args):
    return subprocess.run(
        [sys.executable, os.path.join(HERE, "hf_space_mcp_config.py")] + args,
        capture_output=True, text=True)


VALID = "https://huggingface.co/spaces/drifterpixel/my-space"

# 1-2. Valid Space parsing
check("1. parse_space_url accepts a valid Space URL", hf.parse_space_url(VALID) == ("drifterpixel", "my-space"))
check("2. parse_space_url accepts a trailing slash", hf.parse_space_url(VALID + "/") == ("drifterpixel", "my-space"))

# 3-5, 8. Rejections (bad host / bad path / credentials / scheme)
for label, url in [
    ("bad host", "https://example.com/spaces/owner/name"),
    ("non-Space path (models)", "https://huggingface.co/models/owner/name"),
    ("non-Space path (datasets)", "https://huggingface.co/datasets/owner/name"),
    ("missing name", "https://huggingface.co/spaces/onlyowner"),
    ("extra path segment", "https://huggingface.co/spaces/owner/name/extra"),
    ("credentials", "https://user:pass@huggingface.co/spaces/owner/name"),
    ("http scheme", "http://huggingface.co/spaces/owner/name"),
    ("empty string", ""),
]:
    try:
        hf.parse_space_url(url)
        raised = False
    except ValueError:
        raised = True
    check("3. rejects " + label, raised, url)
    proc = run_cli([url]) if url else run_cli([])
    check("4. CLI exits 2 for " + label, proc.returncode == 2, str(proc.returncode) + proc.stdout + proc.stderr)
    check("5. CLI prints no config JSON for " + label, "mcpServers" not in proc.stdout, proc.stdout)

# 6. Config shape
config = hf.build_config(VALID)
check("6a. config has exactly one mcpServers entry keyed by Space id", list(config.keys()) == ["mcpServers"] and list(config["mcpServers"].keys()) == ["drifterpixel/my-space"], json.dumps(config))
entry = config["mcpServers"]["drifterpixel/my-space"]
check("6b. entry has url/transport/space_id/space_url with derived hf.space MCP URL", entry.get("url") == "https://drifterpixel-my-space.hf.space/gradio_api/mcp/sse" and entry.get("transport") == "sse" and entry.get("space_id") == "drifterpixel/my-space" and entry.get("space_url") == VALID, json.dumps(entry))
check("6c. subdomain slugifies '_' and '.' to '-'", hf.space_subdomain("my_owner", "my.space") == "my-owner-my-space", hf.space_subdomain("my_owner", "my.space"))

# 7. Checklist
checklist = hf.build_checklist(config)
check("7. checklist mentions badge, endpoint, test call and untested note", all(s in checklist for s in ["MCP badge", "gradio_api/mcp/sse", "test call", "UNTESTED"]))

# 9-11. CLI happy path
procj = run_cli([VALID, "--json"])
try:
    jd = json.loads(procj.stdout) if procj.returncode == 0 else {}
except Exception:
    jd = {}
check("9. CLI --json exits 0 and prints only parseable config JSON", procj.returncode == 0 and jd.get("mcpServers", {}).get("drifterpixel/my-space", {}).get("transport") == "sse", procj.stdout + procj.stderr)
proch = run_cli([VALID])
check("10. CLI default prints config JSON then checklist", proch.returncode == 0 and proch.stdout.startswith("{") and "Verification checklist" in proch.stdout, proch.stdout + proch.stderr)
check("11. build_config is deterministic", hf.build_config(VALID) == hf.build_config(VALID))

if failures:
    print()
    print("FAILED checks:")
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print()
print("all checks passed")
