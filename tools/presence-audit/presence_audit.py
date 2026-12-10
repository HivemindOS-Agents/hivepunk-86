#!/usr/bin/env python3
"""presence-audit: offline inventory of direct child folders.
Usage: python3 presence_audit.py [--root PATH]
       python3 presence_audit.py --self-test
For each direct child folder of root (default: parent tools dir of
this tool folder), reports has_self_test (self_test.py present) and
has_readme (README.md present). Sorted JSON list on stdout.
Exit 0 on success (incl. empty root), 2 on error/bad args.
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

def default_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def parse(argv):
    root = None; self_test = False; i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--self-test":
            self_test = True; i += 1
        elif a == "--root":
            if i + 1 >= len(argv): raise ValueError("--root requires a value")
            root = argv[i+1]; i += 2
        elif a.startswith("--root="):
            root = a[7:]; i += 1
            if not root: raise ValueError("--root requires a value")
        else:
            raise ValueError("unknown argument: %r" % a)
    if self_test and root is not None:
        raise ValueError("--self-test takes no --root")
    return root, self_test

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
        check("library exact sorted inventory", inventory(td) == expected)
        r = subprocess.run([sys.executable, here, "--root", td], capture_output=True, text=True)
        ok = r.returncode == 0 and r.stderr == ""
        try: ok = ok and json.loads(r.stdout) == expected
        except Exception: ok = False
        check("CLI exact sorted inventory exit0", ok)
        check("CLI output is sorted-json", r.stdout.strip().startswith('[{"has_readme"'))
        with tempfile.TemporaryDirectory() as empty:
            check("empty root library []", inventory(empty) == [])
            r = subprocess.run([sys.executable, here, "--root=" + empty], capture_output=True, text=True)
            check("empty root CLI [] exit0", r.returncode == 0 and r.stdout.strip() == "[]")
        r = subprocess.run([sys.executable, here, "--root", os.path.join(td, "nope")], capture_output=True, text=True)
        check("missing root exit2 empty stdout", r.returncode == 2 and r.stdout == "" and bool(r.stderr))
        r = subprocess.run([sys.executable, here, "--root", os.path.join(td, "stray.txt")], capture_output=True, text=True)
        check("file-as-root exit2 empty stdout", r.returncode == 2 and r.stdout == "")
        r = subprocess.run([sys.executable, here, "--bogus"], capture_output=True, text=True)
        check("bad arg exit2 empty stdout", r.returncode == 2 and r.stdout == "")
        check("default root is parent tools dir", default_root() == os.path.dirname(os.path.dirname(here)))
    if fails:
        print("FAILURES: %s" % ", ".join(fails)); return 1
    print("all checks passed"); return 0

def main(argv):
    try:
        root, self_test = parse(argv[1:])
    except ValueError as e:
        sys.stderr.write(str(e) + "\n"); return 2
    if self_test:
        return run_self_test()
    try:
        result = inventory(root if root is not None else default_root())
    except (ValueError, OSError) as e:
        sys.stderr.write(str(e) + "\n"); return 2
    sys.stdout.write(json.dumps(result, sort_keys=True) + "\n")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
