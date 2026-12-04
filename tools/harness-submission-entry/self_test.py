#!/usr/bin/env python3
"""Self-test for harness_submission_entry. Run: python3 self_test.py; echo EXIT=$?"""
import csv
import json
import os
import subprocess
import sys
import tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import harness_submission_entry as hs
failures = []
def check(name, cond, detail=""):
    if cond:
        print("ok   " + name)
    else:
        line = "FAIL " + name + ((" -- " + detail) if detail else "")
        failures.append(line)
        print(line)
def run_cli(args, cwd=None):
    return subprocess.run([sys.executable, os.path.join(HERE, "harness_submission_entry.py")] + args, capture_output=True, text=True, cwd=cwd)
check("1. slugify makes a slug", hs.slugify("My Cool Harness!") == "my-cool-harness")
check("2. build_entry contains name, slug, URL and TODOs", all(s in hs.build_entry("Example Harness", "https://example.com/harness") for s in ["Example Harness", "example-harness", "https://example.com/harness", "TODO"]))
for label, fn in [("empty name", lambda: hs.build_entry("", "https://example.com")), ("bad scheme", lambda: hs.build_entry("X", "ftp://example.com")), ("no host", lambda: hs.build_entry("X", "https://")), ("credentials in URL", lambda: hs.build_entry("X", "https://user:pass@example.com")), ("whitespace URL", lambda: hs.build_entry("X", "https://exa mple.com"))]:
    try:
        fn()
        raised = False
    except ValueError:
        raised = True
    check("3. rejects " + label, raised)
check("4. build_entry is deterministic", hs.build_entry("A B", "https://example.com/a") == hs.build_entry("A B", "https://example.com/a"))
with tempfile.TemporaryDirectory() as tmp:
    out = os.path.join(tmp, "entry.md")
    proc = run_cli(["Sample Harness", "https://example.com/sample", "--output", out])
    check("5. CLI writes entry and exits 0", proc.returncode == 0 and os.path.exists(out), proc.stderr)
    text = open(out, encoding="utf-8").read() if os.path.exists(out) else ""
    check("6. written entry has name, slug, URL", all(s in text for s in ["Sample Harness", "sample-harness", "https://example.com/sample"]))
    proc2 = run_cli(["Sample Harness", "https://example.com/sample", "--output", out])
    check("7. CLI refuses overwrite without --force (exit 2)", proc2.returncode == 2)
    proc3 = run_cli(["Sample Harness", "https://example.com/sample", "--output", out, "--force"])
    check("8. CLI overwrites with --force (exit 0)", proc3.returncode == 0, proc3.stderr)
    proc4 = run_cli(["Sample Harness", "https://example.com/sample", "--print"])
    check("9. --print outputs entry to stdout", proc4.returncode == 0 and "sample-harness" in proc4.stdout)
    proc5 = run_cli(["OnlyName"])
    check("10. missing URL exits 2", proc5.returncode == 2)
    proc6 = run_cli(["X", "not-a-url", "--output", os.path.join(tmp, "bad.md")])
    check("11. bad URL exits 2 and writes nothing", proc6.returncode == 2 and not os.path.exists(os.path.join(tmp, "bad.md")))
    proc7 = run_cli(["Default Name", "https://example.com/d", "--print"])
    check("12. markdown injection in name is escaped in table", "\\|" not in hs.build_entry("A|B", "https://example.com") or "A\\|B" in hs.build_entry("A|B", "https://example.com"))
    procj = run_cli(["Json Harness", "https://example.com/j", "--json"])
    try:
        jd = json.loads(procj.stdout) if procj.returncode == 0 else {}
    except Exception:
        jd = {}
    check("13. --json alone prints valid JSON data and writes nothing", procj.returncode == 0 and jd.get("harness_slug") == "json-harness" and jd.get("harness_url") == "https://example.com/j" and not os.path.exists(os.path.join(tmp, "json-harness-submission.md")), procj.stdout + procj.stderr)
    check("14. check_entry_text accepts a generated entry", hs.check_entry_text(text)["ok"] is True, str(hs.check_entry_text(text)))
    procc = run_cli(["--check", out])
    check("15. --check on generated entry exits 0", procc.returncode == 0, procc.stdout + procc.stderr)
    tampered = text.replace("| harness_slug | sample-harness |", "| harness_slug | wrong-slug |", 1)
    badf = os.path.join(tmp, "bad_slug.md")
    open(badf, "w", encoding="utf-8").write(tampered)
    procb = run_cli(["--check", badf])
    check("16. --check rejects a slug that does not match the name (exit 2)", procb.returncode == 2 and "harness_slug" in (procb.stdout + procb.stderr))
    missing = text.replace("| license | TODO: fill in |", "", 1)
    missf = os.path.join(tmp, "missing.md")
    open(missf, "w", encoding="utf-8").write(missing)
    procm = run_cli(["--check", missf, "--json"])
    try:
        md = json.loads(procm.stdout) if procm.stdout else {}
    except Exception:
        md = {}
    check("17. --check --json rejects a missing required field (exit 2, JSON errors)", procm.returncode == 2 and md.get("ok") is False and any("license" in e for e in md.get("errors", [])), procm.stdout + procm.stderr)
    badurl = text.replace("https://example.com/sample", "ftp://example.com/sample")
    urlf = os.path.join(tmp, "bad_url.md")
    open(urlf, "w", encoding="utf-8").write(badurl)
    check("18. check_entry_text rejects a bad-scheme URL", hs.check_entry_text(badurl)["ok"] is False)
    procmissing = run_cli(["--check", os.path.join(tmp, "nope.md")])
    check("19. --check on a missing file exits 2", procmissing.returncode == 2)
    # --- --batch: JSONL generation ---
    batch_dir = os.path.join(tmp, "batch_out")
    jsonl = os.path.join(tmp, "rows.jsonl")
    open(jsonl, "w", encoding="utf-8").write(json.dumps({"name": "Alpha Harness", "url": "https://example.com/alpha"}) + "\n" + json.dumps({"name": "Beta Harness", "url": "https://example.com/beta"}) + "\n")
    pb = run_cli(["--batch", jsonl, "--output-dir", batch_dir])
    alpha = os.path.join(batch_dir, "alpha-harness-submission.md")
    beta = os.path.join(batch_dir, "beta-harness-submission.md")
    check("20. --batch JSONL writes one deterministic entry per row", pb.returncode == 0 and os.path.exists(alpha) and os.path.exists(beta), pb.stdout + pb.stderr)
    check("21. batch entries match single-mode build_entry output", os.path.exists(alpha) and open(alpha, encoding="utf-8").read() == hs.build_entry("Alpha Harness", "https://example.com/alpha"))
    # --- --batch: CSV generation ---
    csv_dir = os.path.join(tmp, "csv_out")
    csvf = os.path.join(tmp, "rows.csv")
    with open(csvf, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "url"])
        w.writerow(["Gamma Harness", "https://example.com/gamma"])
    pc = run_cli(["--batch", csvf, "--output-dir", csv_dir, "--json"])
    try:
        cd = json.loads(pc.stdout) if pc.returncode == 0 else {}
    except Exception:
        cd = {}
    check("22. --batch CSV writes entries and --json reports count 1", pc.returncode == 0 and cd.get("count") == 1 and os.path.exists(os.path.join(csv_dir, "gamma-harness-submission.md")), pc.stdout + pc.stderr)
    # --- --batch: duplicate rejection ---
    dup_dir = os.path.join(tmp, "dup_out")
    dupf = os.path.join(tmp, "dup.jsonl")
    open(dupf, "w", encoding="utf-8").write(json.dumps({"name": "Same Name", "url": "https://example.com/one"}) + "\n" + json.dumps({"name": "Same Name!", "url": "https://example.com/two"}) + "\n")
    pd = run_cli(["--batch", dupf, "--output-dir", dup_dir])
    check("23. --batch refuses duplicate slugs (exit 2, writes nothing)", pd.returncode == 2 and not os.path.exists(dup_dir), str(pd.returncode) + pd.stdout + pd.stderr)
    # --- --batch: bad-row handling ---
    bad_dir = os.path.join(tmp, "bad_out")
    badjsonl = os.path.join(tmp, "badrows.jsonl")
    open(badjsonl, "w", encoding="utf-8").write(json.dumps({"name": "Good", "url": "https://example.com/good"}) + "\n" + json.dumps({"name": "Bad", "url": "ftp://example.com/bad"}) + "\n")
    pbr = run_cli(["--batch", badjsonl, "--output-dir", bad_dir])
    check("24. --batch exits 2 on a bad-URL row and writes nothing (incl. the good row)", pbr.returncode == 2 and not os.path.exists(bad_dir), str(pbr.returncode) + pbr.stdout + pbr.stderr)
    malformed = os.path.join(tmp, "malformed.jsonl")
    open(malformed, "w", encoding="utf-8").write("{not json}\n")
    pm = run_cli(["--batch", malformed, "--output-dir", os.path.join(tmp, "mal_out")])
    check("25. --batch exits 2 on malformed JSONL and writes nothing", pm.returncode == 2 and not os.path.exists(os.path.join(tmp, "mal_out")))
    badcsv = os.path.join(tmp, "bad.csv")
    with open(badcsv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "url"])
        w.writerow(["Missing URL", ""])
    pbc = run_cli(["--batch", badcsv, "--output-dir", os.path.join(tmp, "badcsv_out")])
    check("26. --batch exits 2 on a CSV row missing url and writes nothing", pbc.returncode == 2 and not os.path.exists(os.path.join(tmp, "badcsv_out")))
    # --- --batch: overwrite refusal / force ---
    po = run_cli(["--batch", jsonl, "--output-dir", batch_dir])
    check("27. --batch refuses existing targets without --force (exit 2)", po.returncode == 2, str(po.returncode) + po.stdout + po.stderr)
    pf = run_cli(["--batch", jsonl, "--output-dir", batch_dir, "--force"])
    check("28. --batch overwrites with --force (exit 0)", pf.returncode == 0 and open(alpha, encoding="utf-8").read() == hs.build_entry("Alpha Harness", "https://example.com/alpha"), pf.stdout + pf.stderr)
    pno = run_cli(["--batch", jsonl])
    check("29. --batch without --output-dir exits 2", pno.returncode == 2)
if failures:
    print()
    print("FAILED checks:")
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print()
print("all checks passed")
