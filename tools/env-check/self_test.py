"""Self-test for env_check. Direct import, runtime fixtures, no network."""
import io
import json
import sys
import tempfile
from pathlib import Path

import env_check


def _capture_main(argv, stdin_text=None):
    old_out = sys.stdout
    old_err = sys.stderr
    old_in = sys.stdin
    out = io.StringIO()
    err = io.StringIO()
    sys.stdout = out
    sys.stderr = err
    if stdin_text is not None:
        sys.stdin = io.StringIO(stdin_text)
    try:
        code = env_check.main(argv)
    finally:
        sys.stdout = old_out
        sys.stderr = old_err
        sys.stdin = old_in
    return code, out.getvalue(), err.getvalue()


def check(condition, label):
    if not condition:
        raise AssertionError(label)
    print("ok - " + label)


def run_tests():
    valid = "# comment\n\nFOO=bar\nEMPTY=\nQUOTED=\"hello world\"\nSINGLE='x y'\nexport EXPORTED=1\n"
    result = env_check.parse_text(valid, "valid.env")
    check(result["valid"] is True, "valid text accepted")
    check(result["keys"] == ["EMPTY", "EXPORTED", "FOO", "QUOTED", "SINGLE"], "keys sorted")
    check(result["key_count"] == 5, "key count")
    check(result["errors"] == [], "no errors for valid")

    invalid = "GOOD=1\nBAD LINE\n1BAD=x\n=novalue\nUNCLOSED=\"oops\nGOOD=2\n"
    result = env_check.parse_text(invalid, "bad.env")
    check(result["valid"] is False, "invalid text rejected")
    lines = [e["line"] for e in result["errors"]]
    check(lines == [2, 3, 4, 5, 6], "invalid lines reported with line numbers: " + str(lines))
    check(result["duplicates"] == ["GOOD"], "duplicate detected")
    check(result["keys"] == ["GOOD"], "only good key kept")

    quoted = env_check.parse_text("A='ok'\nB=\"ok\"\n", "<stdin>")
    check(quoted["valid"] is True, "quoted values valid")
    bad_quote = env_check.parse_text("A='ok\n", "<stdin>")
    check(bad_quote["valid"] is False, "unclosed single quote invalid")

    tmp = tempfile.TemporaryDirectory(dir=str(Path.cwd()))
    try:
        root = Path(tmp.name)
        good_path = root / "good.env"
        good_path.write_text(valid, encoding="utf-8")
        code, out, err = _capture_main([str(good_path)])
        check(code == 0, "main exit 0 for valid file")
        check("valid" in out, "valid message")

        code, out, err = _capture_main(["--json", str(good_path)])
        check(code == 0, "json exit 0")
        parsed = json.loads(out)
        check(list(parsed.keys()) == sorted(parsed.keys()), "json keys sorted")
        check(parsed["valid"] is True, "json valid flag")

        bad_path = root / "bad.env"
        bad_path.write_text(invalid, encoding="utf-8")
        code, out, err = _capture_main([str(bad_path)])
        check(code == 1, "main exit 1 for invalid file")
        check("bad.env:2:" in out, "invalid line in output")

        code, out, err = _capture_main([str(root / "missing.env")])
        check(code == 2, "main exit 2 for missing file")
        check(err.strip() != "", "missing file error on stderr")

        code, out, err = _capture_main([], stdin_text="STDIN_KEY=1\n")
        check(code == 0, "stdin valid exit 0")
        code, out, err = _capture_main(["-"], stdin_text="no equals\n")
        check(code == 1, "stdin invalid exit 1")

        code, out, err = _capture_main(["one", "two"])
        check(code == 2, "bad args exit 2")
    finally:
        tmp.cleanup()
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(run_tests())
