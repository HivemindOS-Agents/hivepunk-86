#!/usr/bin/env python3
"""presence-audit: offline inventory of direct child folders.
Usage: python3 presence_audit.py [--root PATH] [--summary] [--strict]
       python3 presence_audit.py --self-test
For each direct child folder of root (default: parent tools dir of
this tool folder), reports has_self_test (self_test.py present) and
has_readme (README.md present). Sorted JSON list on stdout.
--summary prints sorted JSON {total,with_self_test,missing_self_test,
missing_readme} instead. --strict exits 1 if any folder lacks
self_test.py (output still printed). Exit 0 on success (incl. empty
root), 1 only for --strict failure, 2 on error/bad args.
--self-test builds a temp fixture, blocks sockets, exits 0 only if
all checks pass. No network; stdin never read. Stdlib only."""
import json, os, sys

def inventory(root):
    if not os.path.isdir(root):
        raise ValueError("root is not a directory: %r" % root)
    out = []
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if not os.path.isdir(path):
            continue
        out.append({
            "name": name,
            "has_self_test": os.path.isfile(os.path.join(path, "self_test.py")),
            "has_readme": os.path.isfile(os.path.join(path, "README.md")),
        })
    out.sort(key=lambda e: e["name"])
    return out

def summarize(entries):
    entries = sorted(entries, key=lambda e: e["name"])
    return {
        "total": len(entries),
        "with_self_test": sum(1 for e in entries if e["has_self_test"]),
        "missing_self_test": [e["name"] for e in entries if not e["has_self_test"]],
        "missing_readme": [e["name"] for e in entries if not e["has_readme"]],
    }

def default_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def parse(argv):
    root = None; self_test = False; summary = False; strict = False; i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--self-test":
            self_test = True; i += 1
        elif a == "--summary":
            summary = True; i += 1
        elif a.startswith("--summary="):
            raise ValueError("--summary takes no value")
        elif a == "--strict":
            strict = True; i += 1
        elif a.startswith("--strict="):
            raise ValueError("--strict takes no value")
        elif a == "--root":
            if i + 1 >= len(argv): raise ValueError("--root requires a value")
            root = argv[i+1]; i += 2
        elif a.startswith("--root="):
            root = a[7:]; i += 1
            if not root: raise ValueError("--root requires a value")
        else:
            raise ValueError("unknown argument: %r" % a)
    if self_test and (root is not None or summary or strict):
        raise ValueError("--self-test takes no --root/--summary/--strict")
    return root, self_test, summary, strict

def run_self_test():
    import socket, subprocess, tempfile
    class _B(socket.socket):
        def __init__(self, *a, **k): raise RuntimeError("network blocked")
    socket.socket = _B
    socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network blocked"))
    fails = []
    def check(name, cond):
        print(("ok " if cond else "FAIL ") + name)
        if not cond: fails.append(name)
    here = os.path.abspath(__file__)
    def cli(args):
        return subprocess.run([sys.executable, here] + args, capture_output=True, text=True)
    with tempfile.TemporaryDirectory() as td:
        def folder(name, st=False, rm=False):
            p = os.path.join(td, name); os.makedirs(p)
            if st: open(os.path.join(p, "self_test.py"), "w").write("x=1\n")
            if rm: open(os.path.join(p, "README.md"), "w").write("# x\n")
            return p
        folder("beta", st=True)
        folder("alpha", st=True, rm=True)
        folder("gamma")
        folder("delta", rm=True)
        nested = os.path.join(td, "alpha", "nested"); os.makedirs(nested)
        open(os.path.join(nested, "self_test.py"), "w").write("x=1\n")
        open(os.path.join(td, "stray.txt"), "w").write("ignore\n")
        expected = [
            {"has_readme": True, "has_self_test": True, "name": "alpha"},
            {"has_readme": False, "has_self_test": True, "name": "beta"},
            {"has_readme": True, "has_self_test": False, "name": "delta"},
            {"has_readme": False, "has_self_test": False, "name": "gamma"},
        ]
        exp_sum = {"total": 4, "with_self_test": 2, "missing_self_test": ["delta", "gamma"], "missing_readme": ["beta", "gamma"]}
        check("library exact sorted inventory", inventory(td) == expected)
        check("library summarize exact", summarize(inventory(td)) == exp_sum)
        check("library summarize empty", summarize([]) == {"total": 0, "with_self_test": 0, "missing_self_test": [], "missing_readme": []})
        r = cli(["--root", td])
        ok = r.returncode == 0 and r.stderr == ""
        try: ok = ok and json.loads(r.stdout) == expected
        except Exception: ok = False
        check("CLI exact sorted inventory exit0", ok)
        check("CLI output is sorted-json", r.stdout.strip().startswith('[{"has_readme"'))
        r = cli(["--root", td, "--summary"])
        ok = r.returncode == 0 and r.stderr == "" and r.stdout.strip() == json.dumps(exp_sum, sort_keys=True)
        check("CLI --summary exact sorted exit0", ok)
        r = cli(["--root", td, "--strict"])
        ok = r.returncode == 1 and r.stderr == ""
        try: ok = ok and json.loads(r.stdout) == expected
        except Exception: ok = False
        check("CLI --strict missing exit1 default output", ok)
        r = cli(["--root", td, "--summary", "--strict"])
        ok = r.returncode == 1
        try: ok = ok and json.loads(r.stdout) == exp_sum
        except Exception: ok = False
        check("CLI --summary --strict exit1 summary output", ok)
        with tempfile.TemporaryDirectory() as alltd:
            for nm, rm in (("a", True), ("b", False)):
                p = os.path.join(alltd, nm); os.makedirs(p)
                open(os.path.join(p, "self_test.py"), "w").write("x=1\n")
                if rm: open(os.path.join(p, "README.md"), "w").write("# x\n")
            r = cli(["--root", alltd, "--strict"])
            check("CLI --strict all-have exit0", r.returncode == 0)
            r = cli(["--root", alltd, "--summary", "--strict"])
            ok = r.returncode == 0
            try: ok = ok and json.loads(r.stdout) == {"total": 2, "with_self_test": 2, "missing_self_test": [], "missing_readme": ["b"]}
            except Exception: ok = False
            check("CLI --summary --strict all-have exit0", ok)
        with tempfile.TemporaryDirectory() as empty:
            check("empty root library []", inventory(empty) == [])
            r = cli(["--root=" + empty])
            check("empty root CLI [] exit0", r.returncode == 0 and r.stdout.strip() == "[]")
            r = cli(["--root", empty, "--summary", "--strict"])
            ok = r.returncode == 0
            try: ok = ok and json.loads(r.stdout)["total"] == 0
            except Exception: ok = False
            check("empty root --summary --strict exit0", ok)
        for args, nm in ((["--root", os.path.join(td, "nope")], "missing root"), (["--root", os.path.join(td, "stray.txt")], "file-as-root"), (["--bogus"], "bad arg"), (["--summary=x"], "--summary=value"), (["--strict=x"], "--strict=value"), (["--self-test", "--summary"], "--self-test+--summary")):
            r = cli(args)
            check(nm + " exit2 empty stdout", r.returncode == 2 and r.stdout == "")
        check("default root is parent tools dir", default_root() == os.path.dirname(os.path.dirname(here)))
    if fails:
        print("FAILURES: %s" % ", ".join(fails)); return 1
    print("all checks passed"); return 0

def main(argv):
    try:
        root, self_test, summary, strict = parse(argv[1:])
    except ValueError as e:
        sys.stderr.write(str(e) + "\n"); return 2
    if self_test:
        return run_self_test()
    try:
        result = inventory(root if root is not None else default_root())
    except (ValueError, OSError) as e:
        sys.stderr.write(str(e) + "\n"); return 2
    out = summarize(result) if summary else result
    sys.stdout.write(json.dumps(out, sort_keys=True) + "\n")
    if strict and any(not e["has_self_test"] for e in result):
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
