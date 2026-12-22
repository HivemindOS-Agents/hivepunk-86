"""Self-test for slug_check (direct import, no network)."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

import slug_check


def run_main(argv, stdin_text=""):
    old_stdin = sys.stdin
    sys.stdin = io.StringIO(stdin_text)
    out = io.StringIO()
    try:
        with redirect_stdout(out):
            code = slug_check.main(argv)
    finally:
        sys.stdin = old_stdin
    return code, out.getvalue()


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    valid = slug_check.validate_text("abc\nhello-world\nslug-2\n\nxyz9\n")
    check(valid["valid"] is True, "valid text should pass")
    check(valid["count"] == 4, "valid count")
    check(valid["slugs"] == ["abc", "hello-world", "slug-2", "xyz9"], "valid slugs")

    invalid = slug_check.validate_text("Good\n-bad\nbad-\nbad--x\nbad_x\n")
    check(invalid["valid"] is False, "invalid should fail")
    check([e["line"] for e in invalid["errors"]] == [1, 2, 3, 4, 5], "invalid line numbers")

    dup = slug_check.validate_text("one\ntwo\none\n")
    check(dup["valid"] is False, "duplicate should fail")
    check(dup["errors"][0]["line"] == 3 and dup["errors"][0]["message"] == "duplicate slug", "duplicate error")
    check(dup["slugs"] == ["one", "two"], "duplicate slugs kept once")

    empty = slug_check.validate_text("\n  \n")
    check(empty["valid"] is False, "empty should fail")

    keys = sorted(json.loads(json.dumps(valid, sort_keys=True)).keys())
    check(list(json.loads(json.dumps(valid, sort_keys=True)).keys()) == keys, "json sorted keys")

    code, out = run_main([], "good-slug\n")
    check(code == 0 and "OK: 1" in out, "main stdin valid")
    code, out = run_main([], "Bad\n")
    check(code == 1 and "line 1" in out, "main stdin invalid")
    code, out = run_main(["--json"], "a-b\n")
    check(code == 0 and json.loads(out)["valid"] is True, "main json")
    code, out = run_main(["--unknown"], "")
    check(code == 2, "bad args exit 2")
    code, out = run_main(["does-not-exist-slug-file.txt"], "")
    check(code == 2, "missing file exit 2")

    with tempfile.TemporaryDirectory(dir=".") as tmp:
        path = Path(tmp) / "slugs.txt"
        path.write_text("alpha\nbeta-1\n", encoding="utf-8")
        code, out = run_main([str(path)], "")
        check(code == 0 and "OK: 2" in out, "main file valid")
        path.write_text("alpha\nalpha\n", encoding="utf-8")
        code, out = run_main([str(path)], "")
        check(code == 1 and "line 2" in out, "main file duplicate")

    print("All checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
