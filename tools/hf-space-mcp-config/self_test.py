#!/usr/bin/env python3
"""Self-test for hf_space_mcp_config. Run: python3 self_test.py; echo EXIT=$?"""
import csv
import json
import os
import subprocess
import sys
import tempfile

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

# --- --batch: JSONL generation ---
with tempfile.TemporaryDirectory() as tmp:
    batch_dir = os.path.join(tmp, "out")
    jsonl = os.path.join(tmp, "rows.jsonl")
    with open(jsonl, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"url": "https://huggingface.co/spaces/owner/alpha"}) + "\n")
        fh.write(json.dumps({"space_url": "https://huggingface.co/spaces/owner/beta"}) + "\n")
        fh.write("\n")
    pb = run_cli(["--batch", jsonl, "--output-dir", batch_dir])
    alpha_file = os.path.join(batch_dir, "owner-alpha.mcp.json")
    beta_file = os.path.join(batch_dir, "owner-beta.mcp.json")
    check("12. --batch JSONL writes one file per row and exits 0", pb.returncode == 0 and os.path.exists(alpha_file) and os.path.exists(beta_file), pb.stdout + pb.stderr)
    alpha_text = open(alpha_file, encoding="utf-8").read() if os.path.exists(alpha_file) else ""
    check("13. batch file content matches build_config output", alpha_text == json.dumps(hf.build_config("https://huggingface.co/spaces/owner/alpha"), indent=2, sort_keys=True) + "\n", alpha_text)
    # --- --batch: CSV + --json ---
    csv_dir = os.path.join(tmp, "csv_out")
    csvf = os.path.join(tmp, "rows.csv")
    with open(csvf, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["url"])
        w.writerow(["https://huggingface.co/spaces/owner/gamma"])
    pc = run_cli(["--batch", csvf, "--output-dir", csv_dir, "--json"])
    try:
        cd = json.loads(pc.stdout) if pc.returncode == 0 else {}
    except Exception:
        cd = {}
    check("14. --batch CSV writes file and --json reports count 1", pc.returncode == 0 and cd.get("count") == 1 and cd.get("space_ids") == ["owner/gamma"] and os.path.exists(os.path.join(csv_dir, "owner-gamma.mcp.json")), pc.stdout + pc.stderr)
    # --- --batch: duplicates ---
    dup_dir = os.path.join(tmp, "dup_out")
    dupf = os.path.join(tmp, "dup.jsonl")
    with open(dupf, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"url": "https://huggingface.co/spaces/Owner/Alpha"}) + "\n")
        fh.write(json.dumps({"url": "https://huggingface.co/spaces/owner/alpha"}) + "\n")
    pd = run_cli(["--batch", dupf, "--output-dir", dup_dir])
    check("15. --batch refuses duplicate Space ids case-insensitively (exit 2, writes nothing)", pd.returncode == 2 and not os.path.exists(dup_dir), str(pd.returncode) + pd.stdout + pd.stderr)
    slug_dir = os.path.join(tmp, "slug_out")
    slugf = os.path.join(tmp, "slug.jsonl")
    with open(slugf, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"url": "https://huggingface.co/spaces/my_owner/name"}) + "\n")
        fh.write(json.dumps({"url": "https://huggingface.co/spaces/my-owner/name"}) + "\n")
    ps = run_cli(["--batch", slugf, "--output-dir", slug_dir])
    check("16. --batch refuses slug filename collisions (exit 2, writes nothing)", ps.returncode == 2 and not os.path.exists(slug_dir), str(ps.returncode) + ps.stdout + ps.stderr)
    # --- --batch: bad rows write nothing, incl. good rows ---
    bad_dir = os.path.join(tmp, "bad_out")
    badf = os.path.join(tmp, "bad.jsonl")
    with open(badf, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"url": "https://huggingface.co/spaces/owner/good"}) + "\n")
        fh.write(json.dumps({"url": "https://example.com/spaces/owner/bad"}) + "\n")
    pbr = run_cli(["--batch", badf, "--output-dir", bad_dir])
    check("17. --batch exits 2 on a bad-host row and writes nothing (incl. good row)", pbr.returncode == 2 and not os.path.exists(bad_dir), str(pbr.returncode) + pbr.stdout + pbr.stderr)
    malf = os.path.join(tmp, "malformed.jsonl")
    open(malf, "w", encoding="utf-8").write("{not json}\n")
    pm = run_cli(["--batch", malf, "--output-dir", os.path.join(tmp, "mal_out")])
    check("18. --batch exits 2 on malformed JSONL and writes nothing", pm.returncode == 2 and not os.path.exists(os.path.join(tmp, "mal_out")))
    missingf = os.path.join(tmp, "missing.jsonl")
    open(missingf, "w", encoding="utf-8").write(json.dumps({"name": "no url here"}) + "\n")
    pmiss = run_cli(["--batch", missingf, "--output-dir", os.path.join(tmp, "miss_out")])
    check("19. --batch exits 2 when a JSONL object has no url/space_url", pmiss.returncode == 2 and not os.path.exists(os.path.join(tmp, "miss_out")))
    badcsv = os.path.join(tmp, "bad.csv")
    with open(badcsv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["url"])
        w.writerow([""])
    pbc = run_cli(["--batch", badcsv, "--output-dir", os.path.join(tmp, "badcsv_out")])
    check("20. --batch exits 2 on CSV row missing url and writes nothing", pbc.returncode == 2 and not os.path.exists(os.path.join(tmp, "badcsv_out")))
    nohead = os.path.join(tmp, "nohead.csv")
    with open(nohead, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["name"])
        w.writerow(["x"])
    pnh = run_cli(["--batch", nohead, "--output-dir", os.path.join(tmp, "nohead_out")])
    check("21. --batch exits 2 when CSV header has no url/space_url column", pnh.returncode == 2 and not os.path.exists(os.path.join(tmp, "nohead_out")))
    # --- --batch: overwrite refusal / force ---
    po = run_cli(["--batch", jsonl, "--output-dir", batch_dir])
    check("22. --batch refuses existing targets without --force (exit 2)", po.returncode == 2, str(po.returncode) + po.stdout + po.stderr)
    pf = run_cli(["--batch", jsonl, "--output-dir", batch_dir, "--force"])
    check("23. --batch overwrites with --force (exit 0)", pf.returncode == 0 and open(alpha_file, encoding="utf-8").read() == alpha_text, pf.stdout + pf.stderr)
    pno = run_cli(["--batch", jsonl])
    check("24. --batch without --output-dir exits 2", pno.returncode == 2)
    ppos = run_cli(["--batch", jsonl, "--output-dir", os.path.join(tmp, "x"), VALID])
    check("25. --batch with a positional URL exits 2", ppos.returncode == 2)
    pext = run_cli(["--batch", os.path.join(tmp, "rows.txt"), "--output-dir", os.path.join(tmp, "txt_out")])
    open(os.path.join(tmp, "rows.txt"), "w", encoding="utf-8").write(VALID + "\n")
    pext = run_cli(["--batch", os.path.join(tmp, "rows.txt"), "--output-dir", os.path.join(tmp, "txt_out")])
    check("26. --batch exits 2 on unsupported .txt format", pext.returncode == 2 and not os.path.exists(os.path.join(tmp, "txt_out")))

if failures:
    print()
    print("FAILED checks:")
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print()
print("all checks passed")
