"""Self-test for tsv_check. Run alone: python3 self_test.py"""

import contextlib
import io
import json
import tempfile
from pathlib import Path

import tsv_check


def run_main(argv):
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = tsv_check.main(argv)
    return code, out.getvalue(), err.getvalue()


def check(condition, label):
    if not condition:
        raise AssertionError(label)
    print("ok - " + label)


def main():
    here = Path(__file__).parent
    with tempfile.TemporaryDirectory(dir=str(here)) as tmp:
        tmp_path = Path(tmp)
        good = tmp_path / "good.tsv"
        good.write_text("name\tage\tcity\nalice\t30\tOslo\nbob\t25\tLima\n", encoding="utf-8")
        bad = tmp_path / "bad.tsv"
        bad.write_text("a\tb\tc\n1\t2\n", encoding="utf-8")

        # validate_text: valid input
        result = tsv_check.validate_text("a\tb\nc\td\n", source="x.tsv")
        check(result["ok"] is True, "valid text is ok")
        check(result["rows"] == 2 and result["columns"] == 2, "valid rows/columns")
        check(result["errors"] == [] and result["source"] == "x.tsv", "valid errors/source")

        # Single column, consistent, is valid TSV here.
        result = tsv_check.validate_text("one\ntwo\n")
        check(result["ok"] is True and result["columns"] == 1, "single column valid")

        # Empty fields are allowed when counts agree.
        result = tsv_check.validate_text("a\t\tc\n\t\t\n")
        check(result["ok"] is True and result["columns"] == 3, "empty fields allowed")

        # Inconsistent column count, with line number.
        result = tsv_check.validate_text("a\tb\tc\n1\t2\n1\t2\t3\t4\n")
        check(result["ok"] is False, "inconsistent is invalid")
        lines = [e["line"] for e in result["errors"]]
        check(lines == [2, 3], "inconsistent error lines are 2 and 3")
        check("expected 3 columns, found 2" in result["errors"][0]["message"], "inconsistent message")

        # Blank line in the middle and a trailing blank line.
        result = tsv_check.validate_text("a\tb\n\nc\td\n")
        check(result["ok"] is False, "blank line invalid")
        check(result["errors"] == [{"line": 2, "message": "blank line"}], "blank line error at line 2")
        check(result["rows"] == 2, "blank line not counted as row")
        result = tsv_check.validate_text("a\tb\n\n")
        check(result["ok"] is False and result["errors"][0]["line"] == 2, "trailing blank line invalid")
        # A final newline alone is not a blank line.
        result = tsv_check.validate_text("a\tb\n")
        check(result["ok"] is True, "final newline alone is fine")

        # Empty input is invalid.
        result = tsv_check.validate_text("")
        check(result["ok"] is False and result["columns"] == 0 and result["rows"] == 0, "empty input invalid")
        check(result["errors"][0]["message"].startswith("empty input"), "empty input message")

        # Quoting is not special: a tab inside quotes still splits.
        result = tsv_check.validate_text('a\tb\n"x\ty"\tz\n')
        check(result["ok"] is False, "quoted tab still splits (invalid)")
        check(result["errors"][0]["message"] == "expected 2 columns, found 3", "quoted tab count message")
        # Quotes are kept literally in the field count (no unquoting).
        result = tsv_check.validate_text('"a"\t"b"\n"c"\t"d"\n')
        check(result["ok"] is True and result["columns"] == 2, "quotes kept literally")

        # main() on files: exit codes 0 / 1 / 2.
        code, out, _ = run_main([str(good)])
        check(code == 0 and out.startswith("OK:"), "main valid file exits 0")
        check("3 rows" not in out and "2 rows" in out and "3 columns" in out, "main valid summary")
        code, out, _ = run_main([str(bad)])
        check(code == 1 and out.startswith("INVALID:") and "line 2:" in out, "main invalid file exits 1")
        code, out, err = run_main([str(tmp_path / "missing.tsv")])
        check(code == 2 and "cannot read" in err, "main missing file exits 2")
        code, out, err = run_main(["--no-such-flag"])
        check(code == 2, "main bad args exits 2")

        # --json: parses, sorted keys, correct values.
        code, out, _ = run_main(["--json", str(good)])
        check(code == 0, "json valid exits 0")
        data = json.loads(out)
        check(list(data.keys()) == sorted(data.keys()), "json keys sorted")
        check(data == {"columns": 3, "errors": [], "ok": True, "rows": 3, "source": str(good)}, "json valid content")
        check(out == json.dumps(data, sort_keys=True, indent=2) + "\n", "json output is sorted-keys dump")
        code, out, _ = run_main(["--json", str(bad)])
        data = json.loads(out)
        check(code == 1 and data["ok"] is False and data["errors"][0]["line"] == 2, "json invalid content")

        # Stdin path via validate_text default source.
        result = tsv_check.validate_text("x\ty\n", source="stdin")
        check(result["source"] == "stdin" and result["ok"] is True, "stdin source label")

    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
