"""Self-test for ini_check: direct import, runtime fixtures in this folder."""

import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

import ini_check


def run_main(argv, stdin_text=None):
    out = io.StringIO()
    err = io.StringIO()
    old_stdin = sys.stdin
    if stdin_text is not None:
        sys.stdin = io.StringIO(stdin_text)
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ini_check.main(argv)
    finally:
        sys.stdin = old_stdin
    return code, out.getvalue(), err.getvalue()


def check(name, condition):
    if not condition:
        raise AssertionError("FAILED: " + name)
    print("ok - " + name)


def main():
    valid = ini_check.check_text("[server]\nhost = localhost\nport = 8080\n\n[client]\nretries = 3\n", source="valid.ini")
    check("valid file is valid", valid["valid"] is True)
    check("valid sections", valid["sections"] == ["server", "client"])
    check("valid section_count", valid["section_count"] == 2)
    check("valid options_count", valid["options_count"] == 3)
    check("valid no errors", valid["errors"] == [])

    dup_section = ini_check.check_text("[a]\nx = 1\n[a]\ny = 2\n")
    check("duplicate section invalid", dup_section["valid"] is False)
    check("duplicate section error mentions duplicate", any("duplicate" in e for e in dup_section["errors"]))

    dup_option = ini_check.check_text("[a]\nx = 1\nx = 2\n")
    check("duplicate option invalid", dup_option["valid"] is False)
    check("duplicate option error mentions duplicate", any("duplicate" in e for e in dup_option["errors"]))

    missing = ini_check.check_text("x = 1\n")
    check("missing section header invalid", missing["valid"] is False)
    check("missing header error", any("missing section header" in e for e in missing["errors"]))

    empty = ini_check.check_text("  \n")
    check("empty invalid", empty["valid"] is False)
    check("empty error mentions no sections", any("no sections" in e for e in empty["errors"]))

    with tempfile.TemporaryDirectory(dir=".") as tmp:
        good_path = Path(tmp) / "good.ini"
        good_path.write_text("[main]\nkey = value\n", encoding="utf-8")
        code, out, err = run_main([str(good_path)])
        check("main valid exit 0", code == 0)
        check("main valid human output", "valid: yes" in out and "options_count: 1" in out)
        code, out, err = run_main(["--json", str(good_path)])
        check("main json exit 0", code == 0)
        payload = json.loads(out)
        check("json keys sorted in output", out.strip().startswith('{"errors"'))
        check("json payload valid", payload["valid"] is True and payload["sections"] == ["main"])
        bad_path = Path(tmp) / "bad.ini"
        bad_path.write_text("[a]\nx = 1\nx = 2\n", encoding="utf-8")
        code, out, err = run_main([str(bad_path)])
        check("main invalid exit 1", code == 1)
        code, out, err = run_main([str(Path(tmp) / "nope.ini")])
        check("main missing exit 2", code == 2)
    code, out, err = run_main([], stdin_text="[s]\nk = v\n")
    check("stdin exit 0", code == 0)
    check("stdin valid", "valid: yes" in out)
    code, out, err = run_main(["--json"], stdin_text="no header\n")
    check("stdin invalid exit 1", code == 1)
    payload = json.loads(out)
    check("stdin json invalid", payload["valid"] is False)
    # Bad args: argparse exits 2; verify via SystemExit
    try:
        run_main(["--bogus"])
        check("bad args exit 2", False)
    except SystemExit as exc:
        check("bad args exit 2", exc.code == 2)
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
