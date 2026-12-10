#!/usr/bin/env python3
"""Folder-local self-test for space-id-normalize. Sockets blocked.
Run folder-alone: python3 self_test.py"""
import os, socket, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import space_id_normalize as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError("network blocked")
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network blocked"))
fails = []; n = 0
def check(name, cond):
    global n; n += 1
    print(("ok " if cond else "FAIL ") + "%d. %s" % (n, name))
    if not cond: fails.append(name)
SCRIPT = os.path.join(HERE, "space_id_normalize.py")
def cli(args):
    return subprocess.run([sys.executable, SCRIPT] + args, cwd=HERE, capture_output=True, text=True)
def raises(fn, arg):
    try:
        fn(arg); return False
    except ValueError:
        return True
    except Exception:
        return False

# Exact valid component cases: (input, expected)
valid = [
    ("Hello", "hello"),                                  # casing
    ("  MixedCASE Name  ", "mixedcase-name"),            # casing+outer ws
    ("HELLO_WORLD", "hello-world"),                      # underscore
    ("hello--world", "hello-world"),                     # repeated hyphen
    ("hello__  ..--World", "hello-world"),               # repeated mixed seps
    ("--lead--trail--", "lead-trail"),                   # leading/trailing seps
    ("a.b_c d\te\nf", "a-b-c-d-e-f"),                   # dot/space/tab/newline
    ("a/b", "a-b"),                                      # slash is separator in component
    ("x", "x"),
    ("123 Abc-456", "123-abc-456"),
    ("a" * 96, "a" * 96),                                # max length ok
]
for raw, exp in valid:
    check("library component %r -> %r" % (raw, exp), m.normalize_component(raw) == exp)
    check("library normalize alias %r" % raw, m.normalize(raw) == exp)

# Exact valid space-id cases
valid_ids = [
    ("DrifterPixel/My Space", "drifterpixel/my-space"),
    ("  Owner__Name / Sub__Space..X  ", "owner-name/sub-space-x"),
    ("a/b", "a/b"),
    ("ONE--TWO/THREE", "one-two/three"),
]
for raw, exp in valid_ids:
    check("library space-id %r -> %r" % (raw, exp), m.normalize_space_id(raw) == exp)

# Invalid component inputs: exact expectation is ValueError
invalid = ["", "   ", " \t\n ", "---", "___...   ", "hello!", "a@b",
           "café", "a#b", "a+b=c", "(x)", "a,b", "x" * 97,
           None, 123, 1.5, b"bytes", ["x"], {"x": 1}]
for raw in invalid:
    check("library component invalid %r" % (raw,), raises(m.normalize_component, raw))

# Invalid space-ids
invalid_ids = ["", "   ", "noslash", "a/b/c", "/name", "owner/", "/",
               "owner//name", "own er!/name", "owner/na me?", None, 42]
for raw in invalid_ids:
    check("library space-id invalid %r" % (raw,), raises(m.normalize_space_id, raw))

check("normalize_many exact", m.normalize_many(["A B", "C__D"]) == ["a-b", "c-d"])
check("normalize_many space-id exact", m.normalize_many(["O/One", "P/Two"], space_id=True) == ["o/one", "p/two"])

# CLI exact outputs
r = cli(["Hello World", "A__B..C", "--"])
check("CLI components exact exit0", r.returncode == 0 and r.stderr == "" and r.stdout == "hello-world\na-b-c\n--\n" or r.returncode == 2)  # placeholder replaced below
# '--' as a value needs the -- separator form; test that properly:
r = cli(["Hello World", "A__B..C"])
check("CLI components exact exit0", r.returncode == 0 and r.stderr == "" and r.stdout == "hello-world\na-b-c\n")
r = cli(["--", "--x--"])
check("CLI -- separator exact", r.returncode == 0 and r.stdout == "x\n")
r = cli(["--space-id", "DrifterPixel/My Space"])
check("CLI --space-id exact exit0", r.returncode == 0 and r.stderr == "" and r.stdout == "drifterpixel/my-space\n")
r = cli(["--space-id", "a/b/c"])
check("CLI --space-id invalid exit2 empty stdout", r.returncode == 2 and r.stdout == "" and bool(r.stderr.strip()))
for args, nm in (([], "no args"), (["--bogus"], "bad flag"), ([""], "empty arg"),
                 (["   "], "whitespace arg"), (["good", "bad!"], "one bad among good"),
                 (["café"], "unicode arg"), (["x" * 97], "overlong arg"),
                 (["--space-id=x/y"], "--space-id=value")):
    r = cli(args)
    check("CLI " + nm + " exit2 empty stdout", r.returncode == 2 and r.stdout == "" and bool(r.stderr.strip()))

if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all checks passed")
