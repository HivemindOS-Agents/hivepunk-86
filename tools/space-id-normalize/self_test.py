#!/usr/bin/env python3
"""Folder-local self-test for space-id-normalize. No network.

Run alone from this folder: python3 self_test.py
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import space_id_normalize as m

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
    return subprocess.run([sys.executable, os.path.join(HERE, "space_id_normalize.py")] + args,
                          cwd=HERE, input=stdin, capture_output=True, text=True)


def loads(text):
    try:
        return json.loads(text)
    except ValueError:
        return None


EXPECTED = {
    "ok": True, "input": "drifterpixel/my-space",
    "space_id": "drifterpixel/my-space", "owner": "drifterpixel",
    "name": "my-space", "host": "drifterpixel-my-space.hf.space",
    "space_url": "https://huggingface.co/spaces/drifterpixel/my-space",
    "sse": "https://drifterpixel-my-space.hf.space/sse",
    "streamable_http": "https://drifterpixel-my-space.hf.space/mcp",
    "errors": [],
}

# Positive: every accepted form normalizes to the same canonical dict
for label, ref in [
    ("bare", "drifterpixel/my-space"),
    ("host", "drifterpixel-my-space.hf.space"),
    ("host uppercase", "DrifterPixel-My-Space.HF.Space"),
    ("https root", "https://drifterpixel-my-space.hf.space"),
    ("https root slash", "https://drifterpixel-my-space.hf.space/"),
    ("https sse", "https://drifterpixel-my-space.hf.space/sse"),
    ("https sse slash", "https://drifterpixel-my-space.hf.space/sse/"),
    ("https mcp", "https://drifterpixel-my-space.hf.space/mcp"),
    ("https port 443", "https://drifterpixel-my-space.hf.space:443/mcp"),
    ("hf.co spaces url", "https://huggingface.co/spaces/drifterpixel/my-space"),
    ("hf.co spaces slash", "https://huggingface.co/spaces/drifterpixel/my-space/"),
]:
    got = m.normalize_ref(ref)
    want = dict(EXPECTED, input=ref)
    check("normalize %s" % label, got == want)
    check("round-trip %s" % label, m.round_trip(ref) == want)

# Dots in NAME become dashes in host, and come back as dashes (lossy step)
dotted = m.normalize_ref("o/a.b.c")
check("dots become dashes", dotted["host"] == "o-a-b-c.hf.space" and dotted["sse"] == "https://o-a-b-c.hf.space/sse")
check("host of dotted name round-trips to dashed name", m.normalize_ref(dotted["host"])["space_id"] == "o/a-b-c")
check("dashed name round-trips stably", m.round_trip("o/a-b-c")["space_id"] == "o/a-b-c")
check("underscore name", m.normalize_ref("o/a_b")["host"] == "o-a_b.hf.space" and m.round_trip("o/a_b")["space_id"] == "o/a_b")

# Invalid cases
for label, bad in [
    ("empty", ""), ("blank", "  "), ("non-str", None),
    ("no slash", "noslash"), ("three parts", "a/b/c"),
    ("uppercase bare", "Owner/Name"), ("space in ref", "a/b c"),
    ("dotdot segment", "o/.."), ("leading dash segment", "o/-x"),
    ("http", "http://o-s.hf.space/sse"),
    ("credentials", "https://u:p@o-s.hf.space/sse"),
    ("query", "https://o-s.hf.space/sse?x=1"),
    ("fragment", "https://o-s.hf.space/sse#frag"),
    ("bad port", "https://o-s.hf.space:8443/sse"),
    ("non-hf host url", "https://example.com/sse"),
    ("hf.space no owner dash", "https://solo.hf.space/sse"),
    ("hf.space dotted prefix", "https://a.b-s.hf.space/sse"),
    ("hf.space bad path", "https://o-s.hf.space/other"),
    ("hf.space deep path", "https://o-s.hf.space/sse/extra"),
    ("bare host with path", "o-s.hf.space/sse"),
    ("bare host with port", "o-s.hf.space:443"),
    ("hf.co wrong path", "https://huggingface.co/o/s"),
    ("hf.co missing name", "https://huggingface.co/spaces/o"),
    ("hf.co extra segment", "https://huggingface.co/spaces/o/s/tree"),
    ("hf.co query", "https://huggingface.co/spaces/o/s?x=1"),
]:
    check("rejects %s" % label, raises(lambda b=bad: m.normalize_ref(b)))

# CLI: default mode
r = cli(["drifterpixel/my-space"])
check("CLI default exit 0", r.returncode == 0 and r.stderr == "")
check("CLI default lines", r.stdout == "space_id: drifterpixel/my-space\nowner: drifterpixel\nname: my-space\nhost: drifterpixel-my-space.hf.space\nspace_url: https://huggingface.co/spaces/drifterpixel/my-space\nsse: https://drifterpixel-my-space.hf.space/sse\nstreamable-http: https://drifterpixel-my-space.hf.space/mcp\n")
r = cli(["https://drifterpixel-my-space.hf.space/mcp"])
check("CLI url form same canonical", r.returncode == 0 and "space_id: drifterpixel/my-space" in r.stdout)
r = cli([])
check("CLI no args exit 2 empty stdout", r.returncode == 2 and r.stdout == "")
r = cli(["a/b", "extra"])
check("CLI extra arg exit 2", r.returncode == 2 and r.stdout == "")
r = cli(["--bogus", "a/b"])
check("CLI unknown flag exit 2", r.returncode == 2 and r.stdout == "")
r = cli(["http://o-s.hf.space/sse"])
check("CLI invalid exit 2 empty stdout", r.returncode == 2 and r.stdout == "" and "https" in r.stderr)
r = cli(["o/s"], stdin="https://example.com\n")
check("CLI stdin not read", r.returncode == 0 and "o-s.hf.space" in r.stdout)

# CLI: --json mode (stable schema, exit codes unchanged)
r = cli(["--json", "drifterpixel/my-space"])
check("--json positive", r.returncode == 0 and r.stderr == "" and loads(r.stdout) == EXPECTED)
check("--json single line", r.stdout.count(chr(10)) == 1)
r = cli(["drifterpixel-my-space.hf.space", "--json"])
check("--json after ref", r.returncode == 0 and loads(r.stdout) == dict(EXPECTED, input="drifterpixel-my-space.hf.space"))
r = cli(["--json"])
obj = loads(r.stdout)
check("--json no args exit 2 schema", r.returncode == 2 and r.stderr == "" and obj is not None and obj["ok"] is False and obj["input"] is None and obj["space_id"] is None and obj["sse"] is None and obj["streamable_http"] is None and bool(obj["errors"]))
for bad in ("https://u:p@o-s.hf.space/sse", "https://o-s.hf.space/sse?x=1", "Owner/Name", "https://example.com/sse"):
    r = cli(["--json", bad])
    obj = loads(r.stdout)
    check("--json invalid %r exit 2" % bad, r.returncode == 2 and r.stderr == "" and obj is not None and obj["ok"] is False and obj["input"] == bad and obj["space_id"] is None and bool(obj["errors"]))
r = cli(["--json", "o/s"], stdin="x\n")
check("--json stdin not read", r.returncode == 0 and loads(r.stdout)["ok"] is True)
check("no writes in tool folder", not any(f.endswith(".json") and f != "README.md" for f in os.listdir(HERE)))

if fails:
    print("FAILED: %s" % ", ".join(fails))
    sys.exit(1)
print("all checks passed")
