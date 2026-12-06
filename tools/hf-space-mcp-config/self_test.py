#!/usr/bin/env python3
"""Self-test for hf_space_mcp_config.py (stdlib only, no network)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "hf_space_mcp_config.py")
sys.path.insert(0, HERE)
import hf_space_mcp_config as m

VALID = "https://huggingface.co/spaces/drifterpixel/my-space"
VALID2 = "https://huggingface.co/spaces/alice/other_space"
failures = []
count = [0]


def check(label, cond, extra=""):
    count[0] += 1
    if cond:
        print("ok %3d. %s" % (count[0], label))
    else:
        failures.append(label)
        print("FAIL %d. %s %s" % (count[0], label, extra))


def run_cli(args, stdin_text=None):
    return subprocess.run([sys.executable, CLI] + args, input=stdin_text if stdin_text is not None else "", capture_output=True, text=True, cwd=HERE)


def expect_error(label, url):
    try:
        m.build_config(url)
        check(label, False, "(no error)")
    except ValueError:
        check(label, True)


cfg = m.build_config(VALID)
check("valid Space builds expected config", cfg == {"mcpServers": {"drifterpixel/my-space": {"url": "https://drifterpixel-my-space.hf.space/gradio_api/mcp/sse", "transport": "sse", "space_id": "drifterpixel/my-space", "space_url": VALID}}}, repr(cfg))
check("trailing slash accepted", m.build_config(VALID + "/") == cfg)
expect_error("bad host rejected", "https://example.com/spaces/a/b")
expect_error("non-Space path rejected", "https://huggingface.co/models/a/b")
expect_error("missing segment rejected", "https://huggingface.co/spaces/onlyowner")
expect_error("extra segment rejected", "https://huggingface.co/spaces/a/b/c")
expect_error("credentials rejected", "https://u:p@huggingface.co/spaces/a/b")
expect_error("http rejected", "http://huggingface.co/spaces/a/b")
expect_error("query rejected", VALID + "?x=1")
expect_error("empty rejected", "")
check("subdomain slugifies underscore/dot", m.space_subdomain("My_Owner", "a.b_c") == "my-owner-a-b-c")
cl = m.build_checklist(cfg)
check("checklist mentions badge and UNTESTED", "MCP badge" in cl and "UNTESTED" in cl)
check("deterministic config", json.dumps(m.build_config(VALID), sort_keys=True) == json.dumps(cfg, sort_keys=True))
check("bare URL JSONL line accepted", m.parse_jsonl_text(VALID + "\n") == [(1, VALID)])
check("quoted URL JSONL line accepted", m.parse_jsonl_text(json.dumps(VALID) + "\n") == [(1, VALID)])
try:
    m.parse_jsonl_text("{not json}\n"); check("malformed JSON still rejected", False)
except ValueError:
    check("malformed JSON still rejected", True)
check("dry_run_manifest shape", m.dry_run_manifest(m.plan_batch([(1, VALID), (2, VALID2)]), ["out/a.mcp.json", "out/b.mcp.json"]) == {"planned_files": ["out/a.mcp.json", "out/b.mcp.json"], "count": 2, "urls": [VALID, VALID2]})

r = run_cli([VALID]); check("CLI valid exits 0 with JSON", r.returncode == 0 and '"mcpServers"' in r.stdout, r.stderr)
r = run_cli([VALID, "--json"]); check("CLI --json prints only JSON", r.returncode == 0 and json.loads(r.stdout) == cfg)
r = run_cli(["https://example.com/spaces/a/b"]); check("CLI bad host exits 2", r.returncode == 2 and r.stdout == "")
r = run_cli([]); check("CLI no args exits 2", r.returncode == 2)
r = run_cli([VALID, "--bogus"]); check("CLI unknown flag exits 2", r.returncode == 2)

with tempfile.TemporaryDirectory() as td:
    inp = os.path.join(td, "rows.jsonl")
    outd = os.path.join(td, "out")
    with open(inp, "w") as fh:
        fh.write(json.dumps(VALID) + "\n" + json.dumps({"url": VALID2}) + "\n\n")
    r = run_cli(["--batch", inp, "--output-dir", outd, "--json"])
    ok = r.returncode == 0 and sorted(os.listdir(outd)) == ["alice-other-space.mcp.json", "drifterpixel-my-space.mcp.json"]
    check("batch JSONL writes one file per Space", ok, r.stderr + str(os.listdir(outd) if os.path.isdir(outd) else None))
    if ok:
        check("batch file content parses as config", json.loads(open(os.path.join(outd, "alice-other-space.mcp.json")).read()) == m.build_config(VALID2))
        s = json.loads(r.stdout); check("batch --json summary", s["count"] == 2 and s["space_ids"] == ["drifterpixel/my-space", "alice/other_space"], r.stdout)
    csv_inp = os.path.join(td, "rows.csv"); outd2 = os.path.join(td, "out2")
    open(csv_inp, "w").write("url\n" + VALID + "\n" + VALID2 + "\n")
    r = run_cli(["--batch", csv_inp, "--output-dir", outd2]); check("batch CSV writes files", r.returncode == 0 and len(os.listdir(outd2)) == 2, r.stderr)
    dup = os.path.join(td, "dup.jsonl"); open(dup, "w").write(VALID + "\n" + VALID.upper().replace("DRIFTERPIXEL", "drifterpixel") + "\n")
    outd3 = os.path.join(td, "out3")
    r = run_cli(["--batch", dup, "--output-dir", outd3]); check("batch duplicate Space exits 2 writes nothing", r.returncode == 2 and not os.path.exists(outd3), r.stderr)
    bad = os.path.join(td, "bad.jsonl"); open(bad, "w").write(VALID + "\nhttps://example.com/spaces/a/b\n")
    outd4 = os.path.join(td, "out4")
    r = run_cli(["--batch", bad, "--output-dir", outd4]); check("batch bad row exits 2 writes nothing (incl good row)", r.returncode == 2 and not os.path.exists(outd4), r.stderr)
    mal = os.path.join(td, "mal.jsonl"); open(mal, "w").write("{not json}\n")
    r = run_cli(["--batch", mal, "--output-dir", os.path.join(td, "out5")]); check("batch malformed JSON exits 2 writes nothing", r.returncode == 2 and not os.path.exists(os.path.join(td, "out5")))
    r = run_cli(["--batch", inp]); check("batch without --output-dir exits 2", r.returncode == 2)
    r = run_cli(["--batch", inp, "--output-dir", outd]); check("batch refuses existing without --force", r.returncode == 2)
    r = run_cli(["--batch", inp, "--output-dir", outd, "--force"]); check("batch overwrites with --force", r.returncode == 0)
    txt = os.path.join(td, "x.txt"); open(txt, "w").write(VALID)
    r = run_cli(["--batch", txt, "--output-dir", os.path.join(td, "out6")]); check("batch unsupported .txt exits 2", r.returncode == 2)
    r = run_cli(["--batch", inp, VALID, "--output-dir", os.path.join(td, "out7")]); check("batch with positional URL exits 2", r.returncode == 2)

with tempfile.TemporaryDirectory() as td:
    outd = os.path.join(td, "out")
    stdin_text = json.dumps(VALID) + "\n" + json.dumps({"space_url": VALID2}) + "\n"
    r = run_cli(["--batch-stdin", "--output-dir", outd, "--json"], stdin_text=stdin_text)
    ok = r.returncode == 0 and sorted(os.listdir(outd)) == ["alice-other-space.mcp.json", "drifterpixel-my-space.mcp.json"]
    check("--batch-stdin writes files from stdin JSONL", ok, r.stderr + r.stdout)
    if ok:
        check("--batch-stdin file content", json.loads(open(os.path.join(outd, "drifterpixel-my-space.mcp.json")).read()) == cfg)
    bare_out = os.path.join(td, "out-bare")
    r = run_cli(["--batch-stdin", "--output-dir", bare_out], stdin_text=VALID + "\n" + VALID2 + "\n")
    check("--batch-stdin accepts bare URL lines", r.returncode == 0 and len(os.listdir(bare_out)) == 2, r.stderr + r.stdout)
    r = run_cli(["--batch-stdin", "--output-dir", outd], stdin_text=stdin_text); check("--batch-stdin refuses existing without --force (exit 2)", r.returncode == 2)
    r = run_cli(["--batch-stdin", "--output-dir", outd, "--force"], stdin_text=stdin_text); check("--batch-stdin overwrites with --force", r.returncode == 0)
    outd2 = os.path.join(td, "out2")
    bad_stdin = json.dumps(VALID) + "\nhttps://example.com/spaces/a/b\n"
    r = run_cli(["--batch-stdin", "--output-dir", outd2], stdin_text=bad_stdin)
    check("--batch-stdin bad row exits 2 writes nothing (incl good row)", r.returncode == 2 and not os.path.exists(outd2), r.stderr)
    dup_stdin = VALID + "\n" + "https://huggingface.co/spaces/DRIFTERPIXEL/MY-SPACE\n"
    r = run_cli(["--batch-stdin", "--output-dir", os.path.join(td, "out3")], stdin_text=dup_stdin)
    check("--batch-stdin duplicate (case-insensitive) exits 2 writes nothing", r.returncode == 2 and not os.path.exists(os.path.join(td, "out3")), r.stderr)
    r = run_cli(["--batch-stdin", "--output-dir", os.path.join(td, "out4")], stdin_text="{bad\n")
    check("--batch-stdin malformed JSON exits 2 writes nothing", r.returncode == 2 and not os.path.exists(os.path.join(td, "out4")))
    r = run_cli(["--batch-stdin", "--output-dir", os.path.join(td, "out5")], stdin_text="")
    check("--batch-stdin empty input exits 2 writes nothing", r.returncode == 2 and not os.path.exists(os.path.join(td, "out5")))
    r = run_cli(["--batch-stdin"], stdin_text=stdin_text)
    check("--batch-stdin without --output-dir (no dry-run) exits 2", r.returncode == 2)
    r = run_cli(["--batch-stdin", "some.jsonl", "--output-dir", os.path.join(td, "out6")], stdin_text=stdin_text)
    check("--batch-stdin with positional exits 2", r.returncode == 2)

with tempfile.TemporaryDirectory() as td:
    inp = os.path.join(td, "rows.jsonl"); open(inp, "w").write(VALID + "\n" + VALID2 + "\n")
    outd = os.path.join(td, "out")
    r = run_cli(["--batch", inp, "--output-dir", outd, "--dry-run"])
    check("--dry-run (file) exits 0, prints plan, writes nothing", r.returncode == 0 and "would write" in r.stdout and "2" in r.stdout and not os.path.exists(outd), r.stdout + r.stderr)
    r = run_cli(["--batch", inp, "--output-dir", outd, "--dry-run", "--json"])
    try:
        s = json.loads(r.stdout)
    except Exception:
        s = {}
    exp_files = [os.path.join(outd, "drifterpixel-my-space.mcp.json"), os.path.join(outd, "alice-other-space.mcp.json")]
    check("--dry-run --json prints only {planned_files,count,urls} manifest", r.returncode == 0 and set(s.keys()) == {"planned_files", "count", "urls"} and s.get("planned_files") == exp_files and s.get("count") == 2 and s.get("urls") == [VALID, VALID2] and "would write" not in r.stdout and not os.path.exists(outd), r.stdout + r.stderr)
    r = run_cli(["--batch", inp, "--dry-run", "--json"])
    try:
        s = json.loads(r.stdout)
    except Exception:
        s = {}
    check("--dry-run --json without --output-dir: bare filenames in planned_files", r.returncode == 0 and s.get("planned_files") == ["drifterpixel-my-space.mcp.json", "alice-other-space.mcp.json"] and s.get("count") == 2 and s.get("urls") == [VALID, VALID2], r.stdout + r.stderr)
    r = run_cli(["--batch-stdin", "--output-dir", outd, "--dry-run", "--json"], stdin_text=VALID + "\n" + VALID2 + "\n")
    try:
        s = json.loads(r.stdout)
    except Exception:
        s = {}
    check("--dry-run --json (--batch-stdin) manifest, writes nothing", r.returncode == 0 and s.get("count") == 2 and s.get("urls") == [VALID, VALID2] and s.get("planned_files") == exp_files and not os.path.exists(outd), r.stdout + r.stderr)
    r = run_cli(["--batch-stdin", "--dry-run", "--json"], stdin_text=VALID + "\n")
    try:
        s = json.loads(r.stdout)
    except Exception:
        s = {}
    check("--dry-run --json (--batch-stdin, no output-dir) count 1", r.returncode == 0 and s.get("count") == 1 and s.get("urls") == [VALID] and s.get("planned_files") == ["drifterpixel-my-space.mcp.json"], r.stdout + r.stderr)
    outd2 = os.path.join(td, "out2")
    r = run_cli(["--batch-stdin", "--output-dir", outd2, "--dry-run"], stdin_text=VALID + "\n" + VALID2 + "\n")
    check("--dry-run (--batch-stdin) exits 0 writes nothing", r.returncode == 0 and "would write" in r.stdout and not os.path.exists(outd2), r.stdout + r.stderr)
    bad = os.path.join(td, "bad.jsonl"); open(bad, "w").write(VALID + "\nhttps://example.com/spaces/a/b\n")
    r = run_cli(["--batch", bad, "--output-dir", os.path.join(td, "out3"), "--dry-run", "--json"])
    check("--dry-run --json validates: bad row exits 2, no stdout, writes nothing", r.returncode == 2 and r.stdout == "" and not os.path.exists(os.path.join(td, "out3")), r.stdout + r.stderr)
    r = run_cli(["--batch-stdin", "--output-dir", os.path.join(td, "out4"), "--dry-run", "--json"], stdin_text=VALID + "\nhttps://example.com/spaces/a/b\n")
    check("--dry-run --json (stdin) bad row exits 2 writes nothing", r.returncode == 2 and r.stdout == "" and not os.path.exists(os.path.join(td, "out4")))
    dupj = os.path.join(td, "dup.jsonl"); open(dupj, "w").write(VALID + "\nhttps://huggingface.co/spaces/DRIFTERPIXEL/MY-SPACE\n")
    r = run_cli(["--batch", dupj, "--output-dir", os.path.join(td, "outdup"), "--dry-run", "--json"])
    check("--dry-run --json duplicate exits 2 writes nothing", r.returncode == 2 and r.stdout == "" and not os.path.exists(os.path.join(td, "outdup")))
    r = run_cli(["--batch", inp, "--output-dir", outd, "--dry-run", "--force"])
    check("--dry-run with --force exits 2", r.returncode == 2)
    os.makedirs(outd); keep = os.path.join(outd, "drifterpixel-my-space.mcp.json"); open(keep, "w").write("ORIGINAL")
    r = run_cli(["--batch", inp, "--output-dir", outd, "--dry-run", "--json"])
    try:
        s = json.loads(r.stdout)
    except Exception:
        s = {}
    check("--dry-run --json over existing files exits 0 and leaves them untouched", r.returncode == 0 and s.get("count") == 2 and open(keep).read() == "ORIGINAL", r.stdout + r.stderr)
    r = run_cli(["--batch", inp, "--output-dir", outd])
    check("non-dry-run still refuses existing after dry-run", r.returncode == 2 and open(keep).read() == "ORIGINAL")

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
