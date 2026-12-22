"""Self-test for toml_check: direct import, runtime fixtures in-folder."""
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

import toml_check


class FakeStdin:
    def __init__(self, data):
        self.buffer = io.BytesIO(data)


def run_main(argv, stdin_data=None):
    out = io.StringIO()
    err = io.StringIO()
    old_stdin = sys.stdin
    code = None
    try:
        if stdin_data is not None:
            sys.stdin = FakeStdin(stdin_data)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = toml_check.main(argv)
            except SystemExit as exc:
                code = exc.code
    finally:
        sys.stdin = old_stdin
    return code, out.getvalue(), err.getvalue()


def check(condition, label):
    if not condition:
        raise AssertionError(label)
    print("ok - " + label)


def main():
    folder = Path(__file__).resolve().parent
    result, code = toml_check.check_text('title = "demo"\ncount = 3\n')
    check(code == 0 and result["valid"] is True, "valid simple TOML exits 0")
    check(result["top_level_type"] == "table", "top-level type is table")
    check(result["top_level_key_count"] == 2, "top-level key count is 2")
    check(result["top_level_keys"] == ["count", "title"], "top-level keys sorted")

    result, code = toml_check.check_text("[owner]\nname = 'Tom'\n")
    check(code == 0 and result["top_level_keys"] == ["owner"], "nested table valid")

    result, code = toml_check.check_text("")
    check(code == 0 and result["top_level_key_count"] == 0, "empty TOML valid with 0 keys")

    result, code = toml_check.check_text("x = [1,\n")
    check(code == 1 and result["valid"] is False, "invalid TOML exits 1")
    check(result["error"] is not None and len(result["error"]) > 0, "invalid TOML reports error")
    check(isinstance(result["line"], int), "invalid TOML reports line")
    check(isinstance(result["column"], int), "invalid TOML reports column")

    with tempfile.TemporaryDirectory(dir=str(folder)) as tmp:
        good = Path(tmp) / "good.toml"
        good.write_text("a = 1\n", encoding="utf-8")
        result, code = toml_check.check_file(str(good))
        check(code == 0 and result["source"] == str(good), "valid file via check_file")
        bad = Path(tmp) / "bad.toml"
        bad.write_text("a = = 1\n", encoding="utf-8")
        result, code = toml_check.check_file(str(bad))
        check(code == 1 and result["valid"] is False, "invalid file via check_file exits 1")
        missing = Path(tmp) / "missing.toml"
        result, code = toml_check.check_file(str(missing))
        check(code == 2 and result["valid"] is False, "missing file exits 2")
        code, out, _err = run_main([str(good)])
        check(code == 0 and "valid TOML" in out, "main valid file exits 0")
        code, out, _err = run_main([str(missing)])
        check(code == 2, "main missing file exits 2")
        code, out, _err = run_main(["--json", str(good)])
        parsed = json.loads(out)
        check(code == 0 and parsed["top_level_keys"] == ["a"], "--json valid file")
        check(list(parsed.keys()) == sorted(parsed.keys()), "--json keys sorted")

    code, out, _err = run_main([], stdin_data=b"k = 'v'\n")
    check(code == 0 and "valid TOML" in out, "stdin valid exits 0")
    code, out, _err = run_main([], stdin_data=b"k = [\n")
    check(code == 1 and "invalid TOML" in out, "stdin invalid exits 1")
    code, out, _err = run_main(["--json"], stdin_data=b"k = 1\n")
    check(code == 0 and json.loads(out)["top_level_key_count"] == 1, "stdin --json valid")
    code, _out, _err = run_main(["--unknown-flag"])
    check(code == 2, "bad args exit 2")

    print("toml-check self-test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
