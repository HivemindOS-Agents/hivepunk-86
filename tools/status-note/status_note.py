#!/usr/bin/env python3
"""Status note for a tools/ tree.
Usage: python3 status_note.py [ROOT] [--strict] [--run-self-tests] [--timeout SECONDS]
Default ROOT is the parent tools dir of this file's folder.
Prints one line per child folder. Exit 0 normally (or in strict mode
only when all strict checks pass; an empty tree passes vacuously),
or in run mode only when at least one child self-test ran and all
pass. Exit 1 on strict failure, on missing/timeout/non-zero child
test, and in --run-self-tests mode on an empty or missing tree
(no tests found counts as failure). Exit 2 on bad args or (without
--run-self-tests) a missing/non-directory root, with empty stdout.
Stdlib only, no network, stdin never read.
Library: scan(root), strict_failures(entries), strict_ok(entries),
run_self_tests(root_or_entries, timeout, executable), run_self_tests_ok(results), parse(argv)."""
import os, subprocess, sys

def default_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def scan(root):
    entries = []
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if not os.path.isdir(path):
            continue
        has = os.path.isfile(os.path.join(path, "self_test.py"))
        flags = []
        if not has:
            flags.append("missing_self_test")
        readme = os.path.join(path, "README.md")
        mentioned = False
        if os.path.isfile(readme):
            try:
                with open(readme, encoding="utf-8", errors="replace") as f:
                    mentioned = "self_test.py" in f.read()
            except OSError:
                mentioned = False
        if has and not mentioned:
            flags.append("self_test_not_mentioned_in_readme")
        entries.append({"name": name, "path": path, "has_self_test": has,
                        "readme_mentions_self_test": mentioned, "flags": flags})
    return entries

def strict_failures(entries):
    out = []
    for e in entries:
        if not e.get("has_self_test") or "self_test_not_mentioned_in_readme" in e.get("flags", []):
            out.append(e["name"])
    return out

def strict_ok(entries):
    return not strict_failures(entries)

def format_entries(entries):
    lines = []
    for e in entries:
        status = ",".join(e["flags"]) if e["flags"] else "ok"
        lines.append("%s: %s" % (e["name"], status))
    return "\n".join(lines) + ("\n" if lines else "")

def run_self_tests(root_or_entries, timeout=120, executable=None):
    """Run each child's self_test.py alone from inside its own folder.
    Accepts a root path (str/PathLike, scanned here) or scan() entries.
    Returns list of dicts: name, path, status in pass/fail/missing/timeout,
    returncode (None for missing/timeout), stdout, stderr. Never raises
    for a child failure; bad timeout raises ValueError."""
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout must be a positive number")
    if isinstance(root_or_entries, (str, os.PathLike)):
        entries = scan(os.fspath(root_or_entries))
    else:
        entries = list(root_or_entries)
    exe = executable or sys.executable
    results = []
    for e in entries:
        path = e.get("path") or e.get("name")
        name = e.get("name") or os.path.basename(os.path.abspath(path))
        test = os.path.join(path, "self_test.py")
        if not os.path.isfile(test):
            results.append({"name": name, "path": path, "status": "missing",
                            "returncode": None, "stdout": "", "stderr": ""})
            continue
        try:
            r = subprocess.run([exe, "self_test.py"], cwd=path, capture_output=True,
                               text=True, timeout=timeout)
            results.append({"name": name, "path": path,
                            "status": "pass" if r.returncode == 0 else "fail",
                            "returncode": r.returncode, "stdout": r.stdout, "stderr": r.stderr})
        except subprocess.TimeoutExpired as ex:
            results.append({"name": name, "path": path, "status": "timeout",
                            "returncode": None,
                            "stdout": ex.stdout.decode() if isinstance(ex.stdout, bytes) else (ex.stdout or ""),
                            "stderr": ex.stderr.decode() if isinstance(ex.stderr, bytes) else (ex.stderr or "")})
    return results

def run_self_tests_ok(results):
    # No tests found counts as failure: empty results -> False.
    # Non-empty lists require every status == pass, so missing/fail/
    # timeout entries still make this False.
    results = list(results)
    return bool(results) and all(r.get("status") == "pass" for r in results)

def parse(argv):
    """Return (root_or_None, strict, run_self_tests_flag, timeout)."""
    root = None; strict = False; run = False; timeout = 120; i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--strict":
            strict = True; i += 1
        elif a == "--run-self-tests":
            run = True; i += 1
        elif a == "--timeout":
            if i + 1 >= len(argv): raise ValueError("--timeout requires a value")
            timeout = _timeout(argv[i+1]); i += 2
        elif a.startswith("--timeout="):
            timeout = _timeout(a[len("--timeout="):]); i += 1
        elif a.startswith("--strict=") or a.startswith("--run-self-tests="):
            raise ValueError("%s takes no value" % a.split("=",1)[0])
        elif a.startswith("-"):
            raise ValueError("unknown argument: %r" % a)
        elif root is None:
            root = a; i += 1
        else:
            raise ValueError("extra argument: %r" % a)
    return root, strict, run, timeout

def _timeout(v):
    if not v: raise ValueError("--timeout requires a value")
    try:
        t = float(v)
    except ValueError:
        raise ValueError("bad --timeout: %r" % v)
    if t != t or t <= 0: raise ValueError("bad --timeout: %r" % v)
    return int(t) if t == int(t) else t

def main(argv):
    try:
        root, strict, run, timeout = parse(argv[1:])
    except ValueError as e:
        sys.stderr.write(str(e) + "\n"); return 2
    root = root or default_root()
    if not os.path.isdir(root):
        sys.stderr.write("root missing or not a directory: %s\n" % root)
        # --run-self-tests on a missing tree: no tests found -> exit 1
        # (empty stdout, like other root errors). Without it: exit 2.
        return 1 if run else 2
    try:
        entries = scan(root)
    except OSError as e:
        sys.stderr.write(str(e) + "\n"); return 1 if run else 2
    out = format_entries(entries)
    failed = strict and not strict_ok(entries)
    if run:
        results = run_self_tests(entries, timeout=timeout)
        for r in results:
            out += "%s: self_test=%s%s\n" % (r["name"], r["status"],
                "" if r["returncode"] is None else " exit=%d" % r["returncode"])
        # Empty tree: results == [] -> run_self_tests_ok is False
        # (no tests found counts as failure) -> exit 1.
        if not run_self_tests_ok(results):
            failed = True
    sys.stdout.write(out)
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
