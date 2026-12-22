"""Self-test for xml_check: direct import, runtime fixtures in this folder."""
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

import xml_check

CHECKS = []


def check(name, condition):
    CHECKS.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def run_main(argv, stdin_text=None):
    out = io.StringIO()
    err = io.StringIO()
    old_stdin = sys.stdin
    if stdin_text is not None:
        fake = io.StringIO(stdin_text)
        fake.buffer = io.BytesIO(stdin_text.encode("utf-8"))
        sys.stdin = fake
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = xml_check.main(argv)
            except SystemExit as exc:
                code = exc.code
    finally:
        sys.stdin = old_stdin
    return code, out.getvalue(), err.getvalue()


def main():
    valid = check_bytes_result = xml_check.check_bytes("a.xml", b'<root a="1"><child/>text</root>')
    check("valid root tag", valid["root_tag"] == "root")
    check("valid element count", valid["element_count"] == 2)
    check("valid attribute count", valid["attribute_count"] == 1)
    check("valid flag", valid["valid"] is True)
    invalid = xml_check.check_bytes("b.xml", b"<root>\n<unclosed>")
    check("invalid flag", invalid["valid"] is False)
    check("invalid line present", isinstance(invalid["line"], int) and invalid["line"] >= 1)
    check("invalid column present", isinstance(invalid["column"], int) and invalid["column"] >= 0)
    check("invalid error present", bool(invalid["error"]))
    empty = xml_check.check_bytes("c.xml", b"")
    check("empty invalid", empty["valid"] is False and empty["line"] is not None)
    root_folder = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(dir=str(root_folder)) as tmp:
        good = Path(tmp) / "good.xml"
        bad = Path(tmp) / "bad.xml"
        good.write_bytes(b'<a x="1" y="2"><b/><b/></a>')
        bad.write_bytes(b"<a><b></a>")
        code, out, _err = run_main([str(good)])
        check("main valid exit 0", code == 0 and "root=a" in out and "elements=3" in out and "attributes=2" in out)
        code, out, _err = run_main([str(bad)])
        check("main invalid exit 1", code == 1 and "invalid" in out and "line=" in out)
        code, out, _err = run_main([str(good), str(bad)])
        check("main mixed exit 1", code == 1)
        code, out, _err = run_main(["--json", str(good)])
        parsed = json.loads(out)
        check("json valid", code == 0 and parsed[0]["valid"] is True and parsed[0]["element_count"] == 3)
        check("json sorted keys", list(parsed[0].keys()) == sorted(parsed[0].keys()))
        check("json exact sorted text", out.index('"attribute_count"') < out.index('"column"') < out.index('"element_count"'))
        code, _out, _err = run_main([str(Path(tmp) / "missing.xml")])
        check("missing exit 2", code == 2)
        code, _out, _err = run_main(["--bogus"])
        check("bad args exit 2", code == 2)
    code, out, _err = run_main([], stdin_text="<stdin-root><x/></stdin-root>")
    check("stdin valid exit 0", code == 0 and "root=stdin-root" in out and "elements=2" in out)
    code, out, _err = run_main(["--json"], stdin_text="<oops>")
    parsed = json.loads(out)
    check("stdin invalid json exit 1", code == 1 and parsed[0]["valid"] is False and parsed[0]["path"] == "<stdin>")
    failed = [name for name, ok in CHECKS if not ok]
    print(str(len(CHECKS) - len(failed)) + "/" + str(len(CHECKS)) + " checks passed")
    if failed:
        print("failed: " + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
