#!/usr/bin/env python3
"""Self-test for caption_motion_check. Run: python3 self_test.py; echo EXIT=$?"""
import csv
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import caption_motion_check as cm

failures = []

def check(name, cond, detail=""):
    if cond:
        print("ok   " + name)
    else:
        line = "FAIL " + name + ((" -- " + detail) if detail else "")
        failures.append(line)
        print(line)

kw = cm.load_keywords()
check("1. walk caption vs walk label matches", cm.classify("walking across", "walk_forward", kw)[0] == "MATCH")
check("2. run caption vs jump label mismatches", cm.classify("running quickly", "jump_up", kw)[0] == "MISMATCH")
check("3. unknown label is UNKNOWN", cm.classify("gestures mysteriously", "unknown_gesture", kw)[0] == "UNKNOWN")
check("4. categories extracts walk", cm.categories("Walking slowly", kw) == {"walk"})

with tempfile.TemporaryDirectory() as tmp:
    sample = os.path.join(HERE, "sample_clips.csv")
    out = os.path.join(tmp, "report.md")
    proc = subprocess.run([sys.executable, os.path.join(HERE, "caption_motion_check.py"), sample, out], capture_output=True, text=True)
    check("5. CLI on sample exits 0", proc.returncode == 0, proc.stderr)
    text = open(out, encoding="utf-8").read() if os.path.exists(out) else ""
    check("6. report says 10 clips checked", "clips checked: 10" in text, text[:200])
    check("7. report flags clip_003 as MISMATCH", "clip_003" in text and "MISMATCH" in text)
    check("8. report marks clip_006 UNKNOWN", "clip_006" in text and "UNKNOWN" in text)
    # Determinism: run again, byte-identical
    out2 = os.path.join(tmp, "report2.md")
    subprocess.run([sys.executable, os.path.join(HERE, "caption_motion_check.py"), sample, out2], capture_output=True, text=True)
    check("9. report is deterministic", open(out2, encoding="utf-8").read() == text)
    # Bad input: missing column
    bad = os.path.join(tmp, "bad.csv")
    with open(bad, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["clip_id", "caption"])
        w.writerow(["x", "walking"])
    proc2 = subprocess.run([sys.executable, os.path.join(HERE, "caption_motion_check.py"), bad, out], capture_output=True, text=True)
    check("10. missing column exits 2", proc2.returncode == 2, repr(proc2.returncode))
    proc3 = subprocess.run([sys.executable, os.path.join(HERE, "caption_motion_check.py")], capture_output=True, text=True)
    check("11. no args exits 2", proc3.returncode == 2)

if failures:
    print()
    print("FAILED checks:")
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print()
print("all checks passed")
