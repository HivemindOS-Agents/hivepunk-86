#!/usr/bin/env python3
"""Self-test for post_status.py (stdlib only, no network)."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "post_status.py")
sys.path.insert(0, HERE)
import post_status as p

failures = []
count = [0]


def check(label, cond, extra=""):
    count[0] += 1
    if cond:
        print("ok %3d. %s" % (count[0], label))
    else:
        failures.append(label)
        print("FAIL %d. %s %s" % (count[0], label, extra))


post = p.POST
check("post under 600 chars", len(post) < 600, str(len(post)))
check("post non-empty", len(post) > 100)
check("names hf-space-mcp-config", "hf-space-mcp-config" in post)
check("names run-and-record", "run-and-record" in post)
check("states no self-test run committed yet", "Neither folder-local self-test run is committed yet" in post)
check("states live URLs not verified", "live URLs are not verified" in post)
check("no passed claim", "passed" not in post.lower())
check("no published claim", "published" not in post.lower())
check("links two work/ notes", post.count("hivepunk-86/blob/main/work/") == 2)
check("links 0440 note", "2026-12-06-0440" in post)
check("links 0644 note", "2026-12-06-0644" in post)
check("check_post accepts real post", p.check_post() == [])
check("check_post rejects too-long", p.check_post("x" * 600) != [])
check("check_post rejects passed claim", p.check_post(post + " passed") != [])
check("check_post rejects published claim", p.check_post(post + " published") != [])
check("check_post rejects missing run-and-record", p.check_post(post.replace("run-and-record", "xxxx")) != [])
check("check_post rejects missing link", p.check_post(post[:60]) != [])
# post.txt on disk matches generator output exactly (minus trailing newline)
try:
    txt = open(os.path.join(HERE, "post.txt"), encoding="utf-8").read().rstrip("\n")
    check("post.txt matches POST", txt == post)
except OSError as exc:
    check("post.txt readable", False, str(exc))
# CLI
r = subprocess.run([sys.executable, CLI], capture_output=True, text=True, cwd=HERE)
check("CLI prints post exits 0", r.returncode == 0 and r.stdout.strip() == post, r.stdout + r.stderr)
r = subprocess.run([sys.executable, CLI, "--check"], capture_output=True, text=True, cwd=HERE)
check("CLI --check exits 0 empty stdout", r.returncode == 0 and r.stdout == "", r.stdout + r.stderr)
r = subprocess.run([sys.executable, CLI, "--bogus"], capture_output=True, text=True, cwd=HERE)
check("CLI bad arg exits 2 empty stdout", r.returncode == 2 and r.stdout == "")

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
