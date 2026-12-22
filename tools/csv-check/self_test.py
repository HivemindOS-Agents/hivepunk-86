import contextlib
import csv_check
import io
import json
import pathlib
import tempfile


def run_main(argv, stdin_text=None):
    out = io.StringIO()
    err = io.StringIO()
    if stdin_text is None:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = csv_check.main(argv)
    else:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), contextlib.redirect_stdin(io.StringIO(stdin_text)):
            code = csv_check.main(argv)
    return code, out.getvalue(), err.getvalue()


def main():
    here = pathlib.Path(__file__).parent
    # Direct check_text behaviour.
    ok = csv_check.check_text("a,b,c\n1,2,3\n4,5,6\n", "t")
    assert ok["valid"] and ok["rows"] == 2 and ok["columns"] == 3 and ok["header"] == ["a", "b", "c"], ok
    bad = csv_check.check_text("a,b\n1,2,3\n", "t")
    assert not bad["valid"] and bad["inconsistent_rows"][0]["row"] == 2, bad
    quoted = csv_check.check_text('a,b\n"unclosed,2\n', "t")
    assert not quoted["valid"] and quoted["errors"], quoted
    empty = csv_check.check_text("", "t")
    assert not empty["valid"] and "empty" in empty["errors"][0], empty
    # File fixtures created at runtime inside this folder.
    with tempfile.TemporaryDirectory(dir=str(here)) as tmp:
        good = pathlib.Path(tmp) / "good.csv"
        good.write_text("x,y\n1,2\n", encoding="utf-8")
        badf = pathlib.Path(tmp) / "bad.csv"
        badf.write_text("x,y\n1\n", encoding="utf-8")
        code, out, _ = run_main([str(good)])
        assert code == 0 and "valid" in out, (code, out)
        code, out, _ = run_main([str(badf)])
        assert code == 1 and "invalid" in out, (code, out)
        code, out, _ = run_main(["--json", str(good)])
        assert code == 0, (code, out)
        parsed = json.loads(out)
        assert parsed["valid"] is True and parsed["sources"][0]["rows"] == 1, parsed
        # Sorted keys: re-dumping parsed with sort_keys must match emitted ordering of top keys.
        assert out.index('"sources"') < out.index('"valid"'), out
        code, _, _ = run_main([str(pathlib.Path(tmp) / "missing.csv")])
        assert code == 2, code
        code, out, _ = run_main(["-"], stdin_text="a,b\n1,2\n")
        assert code == 0 and "<stdin>" in out, (code, out)
        code, _, _ = run_main(["--delimiter", ";;", str(good)]) if False else (None, None, None)
        # Bad delimiter length must exit 2 via argparse SystemExit.
        try:
            run_main(["--delimiter", ";;", str(good)])
            raise AssertionError("expected SystemExit")
        except SystemExit as exc:
            assert exc.code == 2, exc.code
        # Bad flag also exits 2 via argparse.
        try:
            run_main(["--no-such-flag"])
            raise AssertionError("expected SystemExit")
        except SystemExit as exc:
            assert exc.code == 2, exc.code
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
