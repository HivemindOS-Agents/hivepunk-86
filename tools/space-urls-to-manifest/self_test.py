#!/usr/bin/env python3
"""Self-test for space_urls_to_manifest.py (stdlib only, no network)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "space_urls_to_manifest.py")
sys.path.insert(0, HERE)
import space_urls_to_manifest as m

failures = []
count = [0]


def check(label, cond, extra=""):
    count[0] += 1
    if cond:
        print("ok %3d. %s" % (count[0], label))
    else:
        failures.append(label)
        print("FAIL %d. %s %s" % (count[0], label, extra))


def run_cli(args, stdin_text=""):
    return subprocess.run([sys.executable, CLI] + args, input=stdin_text, capture_output=True, text=True, cwd=HERE)


U1 = "https://huggingface.co/spaces/alice/one"
U2 = "https://huggingface.co/spaces/bob/two"

# --- unit: valid ---
check("valid single", m.parse_urls_text(U1 + "\n") == [U1])
check("valid two in order", m.parse_urls_text(U1 + "\n" + U2 + "\n") == [U1, U2])
check("trailing slash canonicalised", m.parse_urls_text(U1 + "/\n") == [U1])
check("surrounding whitespace trimmed", m.parse_urls_text("  " + U1 + "  \n") == [U1])
man = m.build_manifest([U1, U2])
check("manifest shape/order", man == {"planned_files": ["hf-space-mcp-config-1.json", "hf-space-mcp-config-2.json"], "count": 2, "urls": [U1, U2]}, repr(man))
check("manifest count matches lists", man["count"] == len(man["planned_files"]) == len(man["urls"]))
check("planned files unique", len(set(man["planned_files"])) == len(man["planned_files"]))

# --- unit: blanks/comments ---
check("blank lines ignored", m.parse_urls_text("\n\n" + U1 + "\n\n") == [U1])
check("comment lines ignored", m.parse_urls_text("# heading\n" + U1 + "\n") == [U1])
check("indented comment ignored", m.parse_urls_text("   # note\n" + U1 + "\n") == [U1])
check("comments/blanks between urls", m.parse_urls_text(U1 + "\n# mid\n\n" + U2 + "\n") == [U1, U2])
check("comment containing url ignored", m.parse_urls_text("# " + U2 + "\n" + U1 + "\n") == [U1])

# --- unit: duplicates ---
for label, text in [("exact duplicate", U1 + "\n" + U1 + "\n"), ("trailing-slash duplicate", U1 + "\n" + U1 + "/\n"), ("case-insensitive duplicate", U1 + "\nhttps://huggingface.co/spaces/ALICE/ONE\n")]:
    try:
        m.parse_urls_text(text)
        check("duplicate rejected: " + label, False)
    except ValueError:
        check("duplicate rejected: " + label, True)

# --- unit: bad URLs ---
bad_urls = [
    ("http scheme", "http://huggingface.co/spaces/alice/one"),
    ("no scheme", "huggingface.co/spaces/alice/one"),
    ("wrong host", "https://example.com/spaces/alice/one"),
    ("not a Space path", "https://huggingface.co/alice/one"),
    ("missing name", "https://huggingface.co/spaces/alice"),
    ("extra path segment", "https://huggingface.co/spaces/alice/one/extra"),
    ("credentials", "https://u:p@huggingface.co/spaces/alice/one"),
    ("query", U1 + "?x=1"),
    ("fragment", U1 + "#frag"),
    ("whitespace inside", "https://huggingface.co/spaces/alice/o ne"),
    ("invalid segment", "https://huggingface.co/spaces/-alice/one"),
    ("empty host", "https:///spaces/alice/one"),
    ("two urls on one line", U1 + " " + U2),
]
for label, url in bad_urls:
    try:
        m.parse_urls_text(url + "\n")
        check("bad url rejected: " + label, False, url)
    except ValueError:
        check("bad url rejected: " + label, True)

# --- unit: empty ---
for label, text in [("empty file", ""), ("only blanks", "\n  \n\n"), ("only comments", "# a\n# b\n")]:
    try:
        m.parse_urls_text(text)
        check("empty rejected: " + label, False)
    except ValueError:
        check("empty rejected: " + label, True)

# --- CLI ---
with tempfile.TemporaryDirectory() as td:
    def write(name, text):
        p = os.path.join(td, name)
        open(p, "w").write(text)
        return p
    good = write("good.txt", "# spaces\n\n" + U1 + "\n" + U2 + "\n")
    before = sorted(os.listdir(td))
    r = run_cli([good])
    check("CLI valid exits 0", r.returncode == 0, r.stdout + r.stderr)
    try:
        parsed = json.loads(r.stdout)
        check("CLI valid manifest correct", parsed == {"planned_files": ["hf-space-mcp-config-1.json", "hf-space-mcp-config-2.json"], "count": 2, "urls": [U1, U2]}, r.stdout)
    except Exception as exc:
        check("CLI valid manifest is JSON", False, str(exc))
    check("CLI valid writes nothing", sorted(os.listdir(td)) == before)
    dup = write("dup.txt", U1 + "\n" + U1 + "\n")
    r = run_cli([dup])
    check("CLI duplicate exits 2 empty stdout", r.returncode == 2 and r.stdout == "", repr(r.stdout))
    bad = write("bad.txt", "https://example.com/spaces/alice/one\n")
    r = run_cli([bad])
    check("CLI bad url exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    empty = write("empty.txt", "# only comments\n\n")
    r = run_cli([empty])
    check("CLI empty list exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([os.path.join(td, "missing.txt")])
    check("CLI missing file exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([td])
    check("CLI directory arg exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([])
    check("CLI no args exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([good, good])
    check("CLI two args exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = run_cli([], stdin_text=U1 + "\n")
    check("CLI never reads stdin (no args + stdin exits 2)", r.returncode == 2 and r.stdout == "")
    r = run_cli([good], stdin_text="garbage\n")
    check("CLI ignores stdin when file given", r.returncode == 0)
    check("CLI error cases write nothing", sorted(os.listdir(td)) == sorted(before + ["dup.txt", "bad.txt", "empty.txt"]))

print("all checks passed" if not failures else "%d check(s) failed: %s" % (len(failures), "; ".join(failures)))
sys.exit(1 if failures else 0)
