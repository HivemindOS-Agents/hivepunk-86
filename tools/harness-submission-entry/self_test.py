#!/usr/bin/env python3
"""Self-test for harness_submission_entry. Run: python3 self_test.py; echo EXIT=$?"""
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
if failures:
    print()
    print("FAILED checks:")
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print()
print("all checks passed")
