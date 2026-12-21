#!/usr/bin/env python3
"""Self-test: blocks sockets, builds fixtures inside this folder, checks the
library, text output, JSON output, and exit codes 0/1/2. Exits 0 only if all
checks pass. No network, no files outside a temp dir inside this folder."""
import json
import socket
import subprocess
import sys
import tempfile
from pathlib import Path


def _blocked(*args, **kwargs):
    raise RuntimeError("network is blocked in self-test")


socket.socket = _blocked
socket.create_connection = _blocked

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import path_traversal_check as ptc  # noqa: E402

CHECKS = []


def check(name, fn):
    try:
        fn()
    except Exception as exc:  # noqa: BLE001
        CHECKS.append((name, f"FAIL {name}: {exc!r}"))
    else:
        CHECKS.append((name, f"ok {len(CHECKS) + 1}. {name}"))


def expect(cond, msg):
    if not cond:
        raise AssertionError(msg)


def cli(args):
    return subprocess.run([sys.executable, str(HERE / "path_traversal_check.py"), *args],
                          capture_output=True, text=True)


def main():
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        root = Path(tmp) / "root"
        root.mkdir()
        (root / "a").mkdir()

        def t1():
            expect(ptc.normalize_candidate("a/b.txt") == {"ok": True, "path": "a/b.txt", "reason": None}, "plain")
        check("plain inside path ok", t1)

        def t2():
            expect(ptc.normalize_candidate("./a/../b")["path"] == "b", "dotdot inside")
            expect(ptc.normalize_candidate("a/./b")["path"] == "a/b", "dot")
            expect(ptc.normalize_candidate(".")["path"] == ".", "root itself")
            expect(ptc.normalize_candidate("a/..")["path"] == ".", "back to root")
        check("dot and internal .. normalize", t2)

        def t3():
            for bad in ("../x", "a/../../x", "..\\x", "a\\..\\..\\x", "..", "../"):
                r = ptc.normalize_candidate(bad)
                expect(not r["ok"] and r["path"] is None and "escapes root" in r["reason"], bad)
        check(".. escapes rejected", t3)

        def t4():
            for bad in ("/etc/passwd", "C:\\x", "C:/x", "\\\\share\\x", "", "a\x00b"):
                r = ptc.normalize_candidate(bad)
                expect(not r["ok"] and r["path"] is None, repr(bad))
        check("absolute/empty/NUL rejected", t4)

        def t5():
            rep = ptc.check_candidates(str(root), ["a/b", "../x"])
            expect(rep["ok"] is False and len(rep["results"]) == 2, "mixed report")
            expect(rep["results"][0]["ok"] and not rep["results"][1]["ok"], "mixed flags")
            expect(ptc.check_candidates(str(root), [])["ok"] is True, "no candidates ok")
        check("check_candidates aggregates", t5)

        def t6():
            for bad in ([], ["--bogus"], ["--json", "--json", str(root)]):
                try:
                    ptc.parse(bad)
                except ValueError:
                    pass
                else:
                    raise AssertionError(f"parse accepted {bad}")
            expect(ptc.parse(["--json", str(root), "a"]) == (True, str(root), ["a"]), "parse ok")
        check("parse rejects bad args", t6)

        def t7():
            p = cli([str(root), "a/b", "./c"])
            expect(p.returncode == 0 and p.stderr == "", f"exit0 {p.returncode} {p.stderr!r}")
            expect(p.stdout == "ok a/b -> a/b\nok ./c -> c\n", repr(p.stdout))
        check("cli text exit0 exact", t7)

        def t8():
            p = cli([str(root), "a/b", "../x", "/etc/passwd"])
            expect(p.returncode == 1 and p.stderr == "", f"exit1 {p.returncode}")
            lines = p.stdout.splitlines()
            expect(lines[0] == "ok a/b -> a/b" and lines[1].startswith("reject ../x: ")
                   and lines[2].startswith("reject /etc/passwd: "), repr(p.stdout))
        check("cli text exit1 exact-ish", t8)

        def t9():
            p = cli(["--json", str(root), "a/b", "../x"])
            expect(p.returncode == 1, "json exit1")
            obj = json.loads(p.stdout)
            expect(p.stdout == json.dumps(obj, sort_keys=True) + "\n", "one-line sorted json")
            expect(obj["ok"] is False and obj["root"] == str(root), "json fields")
            expect(obj["results"][0] == {"candidate": "a/b", "ok": True, "path": "a/b", "reason": None}, "json r0")
            expect(obj["results"][1]["ok"] is False and obj["results"][1]["path"] is None, "json r1")
        check("cli json exit1 object", t9)

        def t10():
            p = cli(["--json", str(root), "a"])
            expect(p.returncode == 0 and json.loads(p.stdout)["ok"] is True, "json exit0")
        check("cli json exit0", t10)

        def t11():
            for args in ([], ["--bogus", str(root)], [str(root / "a" / "b")], [str(root / "nope"), "a"],
                         [str(root / "a" / "b.txt") if (root / "a" / "b.txt").exists() else str(root / "a"), "--json=1"]):
                p = cli(args)
                expect(p.returncode == 2 and p.stdout == "" and p.stderr.startswith("error: "), repr((args, p.returncode, p.stdout, p.stderr)))
        check("cli bad args/missing root exit2 empty stdout", t11)

    for _, line in CHECKS:
        print(line)
    failed = [line for _, line in CHECKS if line.startswith("FAIL")]
    if failed:
        print(f"{len(failed)} check(s) failed")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
