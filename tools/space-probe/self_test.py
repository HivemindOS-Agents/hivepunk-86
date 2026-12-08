#!/usr/bin/env python3
"""Folder-local self-test for space-probe. No network.

Run alone from this folder: python3 self_test.py
Uses a mocked opener, so probe_url never touches the network.
"""
import json
import os
import subprocess
import sys
import tempfile
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import space_probe as sp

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
    return subprocess.run([sys.executable] + args, cwd=HERE, input=stdin, capture_output=True, text=True)


class FakeResp:
    def __init__(self, status, url):
        self.status = status
        self._url = url
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False
    def geturl(self):
        return self._url


def ok_opener(req, timeout=None):
    return FakeResp(200, "https://example.com/")


def notfound_opener(req, timeout=None):
    raise urllib.error.HTTPError(req.full_url, 404, "Not Found", None, None)


def fail_opener(req, timeout=None):
    raise urllib.error.URLError("connection refused")


check("validate ok", sp.validate_url("https://example.com/x") == "https://example.com/x")
check("validate rejects ftp", raises(lambda: sp.validate_url("ftp://example.com")))
check("validate rejects no host", raises(lambda: sp.validate_url("https://")))
check("validate rejects credentials", raises(lambda: sp.validate_url("https://user:pw@example.com")))
check("validate rejects space", raises(lambda: sp.validate_url("https://exa mple.com")))
check("validate rejects empty", raises(lambda: sp.validate_url("")))
check("build responds true", sp.build_record("https://example.com", 200, 12)["responds"] is True)
check("build responds false on null status", sp.build_record("https://example.com", None, 5, error="boom")["responds"] is False)
check("build tls true for https response", sp.build_record("https://example.com", 200, 1)["tls_present"] is True)
check("build tls false for http", sp.build_record("http://example.com", 200, 1)["tls_present"] is False)
check("build rejects bad status", raises(lambda: sp.build_record("https://example.com", 99, 1)))
check("build rejects negative time", raises(lambda: sp.build_record("https://example.com", 200, -1)))
rec = sp.probe_url("https://example.com", opener=ok_opener)
check("probe mocked 200 responds", rec["responds"] is True and rec["status_code"] == 200 and rec["final_url"] == "https://example.com/")
rec = sp.probe_url("https://example.com/missing", opener=notfound_opener)
check("probe mocked 404 still responds", rec["responds"] is True and rec["status_code"] == 404)
rec = sp.probe_url("https://example.com", opener=fail_opener)
check("probe mocked failure not responds", rec["responds"] is False and rec["status_code"] is None and bool(rec["error"]))
check("probe rejects bad url", raises(lambda: sp.probe_url("ftp://example.com", opener=ok_opener)))
check("probe rejects bad timeout", raises(lambda: sp.probe_url("https://example.com", timeout=0, opener=ok_opener)))
check("summarize", sp.summarize([sp.build_record("https://a.example", 200, 1), sp.build_record("https://b.example", None, 2, error="x")]) == {"count": 2, "responds_count": 1, "urls": ["https://a.example", "https://b.example"]})
check("default url is asked discussion", sp.DEFAULT_URL == "https://huggingface.co/spaces/kulkas2pintu/wan777/discussions/14")
check("parse_args defaults", sp.parse_args([])[0] == sp.DEFAULT_URL and sp.parse_args([])[2] == "jsonl")
check("parse_args bad format", raises(lambda: sp.parse_args(["--format", "yaml"])))
check("parse_args two urls", raises(lambda: sp.parse_args(["https://a.example", "https://b.example"])))
check("parse_args unknown flag", raises(lambda: sp.parse_args(["--nope"])))
check("parse_args bad timeout", raises(lambda: sp.parse_args(["--timeout", "0"])))

with tempfile.TemporaryDirectory() as tmp:
    before = set(os.listdir(HERE))
    r = cli([os.path.join(HERE, "space_probe.py"), "ftp://example.com"])
    check("CLI invalid url exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    r = cli([os.path.join(HERE, "space_probe.py"), "--format=yaml", "https://example.com"])
    check("CLI bad format exits 2 empty stdout", r.returncode == 2 and r.stdout == "")
    # stdin must not be read as the URL: an invalid URL argument
    # still exits 2 even when stdin holds a valid-looking URL.
    # (A no-URL run probes the default URL and exits 0, so it
    # cannot be used for this check without touching the network.)
    r = cli([os.path.join(HERE, "space_probe.py"), "ftp://example.com"], stdin="https://example.com\n")
    check("CLI stdin not read as url", r.returncode == 2 and r.stdout == "")
    check("no writes in tool folder after CLI cases", set(os.listdir(HERE)) == before)
    # Ledger append is exercised offline by writing a mocked record the same way main does.
    led = os.path.join(tmp, "ledger.jsonl")
    with open(led, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(sp.probe_url("https://example.com", opener=ok_opener), sort_keys=True) + "\n")
    with open(led, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    check("ledger round-trip" , len(lines) == 1 and json.loads(lines[0])["responds"] is True)

if fails:
    print("FAILED: %s" % ", ".join(fails))
    sys.exit(1)
print("all checks passed")
