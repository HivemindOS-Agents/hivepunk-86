#!/usr/bin/env python3
"""Self-test for csv_schema_check.py. No network; sockets are blocked.

Run: cd tools/csv-schema-check && python3 self_test.py
Exits 0 only when every check passes.
"""
import socket


def _blocked(*args, **kwargs):
    raise RuntimeError("network access is blocked in self_test")


socket.socket = _blocked
socket.create_connection = _blocked
socket.getaddrinfo = _blocked

import io
import json
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import csv_schema_check as tool

CHECKS = []


def check(name, cond):
    CHECKS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)


def cli(args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = tool.main(args)
    return code, out.getvalue(), err.getvalue()


def write(path, text):
    path.write_text(text, encoding="utf-8")
    return str(path)


def main():
    # --- library: check_schema ---
    r = tool.check_schema(["a", "b"], ["a", "b"])
    check("schema exact ok", r["ok"] and r["missing"] == [] and r["extra"] == [])
    r = tool.check_schema(["a", "c"], ["a", "b"])
    check("schema missing+extra", not r["ok"] and r["missing"] == ["b"] and r["extra"] == ["c"])
    r = tool.check_schema(["a", "c"], ["a", "b"], allow_missing=True, allow_extra=True)
    check("schema allow missing+extra", r["ok"])
    r = tool.check_schema(["b", "a"], ["a", "b"])
    check("schema order ignored by default", r["ok"] and r["order_ok"] is False)
    r = tool.check_schema(["b", "a"], ["a", "b"], strict_order=True)
    check("schema strict order fails", not r["ok"])
    r = tool.check_schema(["a", "a", "b"], ["a", "b"])
    check("schema duplicate header", not r["ok"] and r["duplicates"] == ["a"])
    check("parse_expected strips", tool.parse_expected(" a , b ") == ["a", "b"])
    for bad in ("", "a,,b", "a,a"):
        try:
            tool.parse_expected(bad)
            check("parse_expected rejects %r" % bad, False)
        except tool.UsageError:
            check("parse_expected rejects %r" % bad, True)

    # --- file + CLI, fixtures created inside this folder at run time ---
    with tempfile.TemporaryDirectory(dir=str(Path(__file__).resolve().parent)) as td:
        td = Path(td)
        good = write(td / "good.csv", "name,age,city\nAnn,30,Oslo\n\nBob,25,Lima\n")
        code, out, err = cli([good, "--expected", "name,age,city"])
        check("cli good exit0", code == 0 and out.startswith("OK:") and err == "")
        code, out, err = cli([good, "--expected", "name,age,city", "--json"])
        data = json.loads(out)
        check("cli good json", code == 0 and data["ok"] is True
              and data["rows_checked"] == 2 and data["row_errors"] == [])
        check("cli json one line", out.count("\n") == 1)

        bad = write(td / "bad.csv", "name,age,zip\nAnn,30\nBob,25,00100,extra\n")
        code, out, err = cli([bad, "--expected", "name,age,city"])
        check("cli bad exit1", code == 1 and "missing: city" in out and "extra: zip" in out)
        code, out, err = cli([bad, "--expected", "name,age,city", "--json"])
        data = json.loads(out)
        check("cli bad json rows", code == 1 and data["ok"] is False
              and [e["line"] for e in data["row_errors"]] == [2, 3]
              and data["row_errors"][0]["fields"] == 2)
        code, out, err = cli([bad, "--expected", "name,age", "--allow-extra"])
        check("cli allow-extra still bad row", code == 1 and "missing" not in out)

        empty = write(td / "empty.csv", "")
        code, out, err = cli([empty, "--expected", "a"])
        check("cli empty file exit1", code == 1 and "no header" in out)

        code, out, err = cli([str(td / "nope.csv"), "--expected", "a"])
        check("cli missing file exit2", code == 2 and out == "" and err != "")
        code, out, err = cli([good])
        check("cli missing expected exit2", code == 2 and out == "" and err != "")
        code, out, err = cli([good, "--expected", "a", "--bogus"])
        check("cli unknown option exit2", code == 2 and out == "")
        code, out, err = cli([good, "--expected", "name,age,city", "extra.csv"])
        check("cli extra positional exit2", code == 2 and out == "")
        code, out, err = cli([])
        check("cli no args exit2", code == 2 and out == "")

        # BOM + quoted comma field
        bom = write(td / "bom.csv", "\ufeffname,note\nAnn,\"x,y\"\n")
        code, out, err = cli([bom, "--expected", "name,note", "--json"])
        data = json.loads(out)
        check("cli bom+quoted ok", code == 0 and data["header"] == ["name", "note"])

        # library check_file agrees with CLI
        res = tool.check_file(good, ["name", "age", "city"])
        check("check_file ok", res["ok"] and res["rows_checked"] == 2)
        try:
            tool.check_file(str(td / "nope.csv"), ["a"])
            check("check_file missing raises OSError", False)
        except OSError:
            check("check_file missing raises OSError", True)

    failed = [n for n, ok in CHECKS if not ok]
    print("%d/%d checks passed" % (len(CHECKS) - len(failed), len(CHECKS)))
    if failed:
        print("failed: " + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
