"""Self-test for json_check.py.

Direct import by name (this folder is on sys.path when run as
``python3 self_test.py``). Fixtures are created at run time in a
TemporaryDirectory inside this folder. No network, no socket.
Exits 0 only when every check passes.
"""

import contextlib
import io
import json
from pathlib import Path
import tempfile

import json_check


def _check(condition, label):
    if not condition:
        raise AssertionError(label)
    print("ok - " + label)


def _run_main(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = json_check.main(argv)
    return code, out.getvalue()


def run_tests():
    # --- valid top-level kinds, via validate_text ---
    cases = [
        ('{"a": 1}', "object", "dict"),
        ("[1, 2]", "array", "list"),
        ('"hello"', "string", "str"),
        ("42", "number", "int"),
        ("3.5", "number", "float"),
        ("true", "boolean", "bool"),
        ("false", "boolean", "bool"),
        ("null", "null", "NoneType"),
    ]
    for text, kind, py_type in cases:
        result = json_check.validate_text(text, source="case")
        _check(result["valid"] is True and result["error"] is None,
               "valid: " + text)
        _check(result["top_level_kind"] == kind, "kind: " + text)
        _check(result["python_type"] == py_type, "type: " + text)
        _check(result["char_count"] == len(text), "chars: " + text)

    # --- invalid inputs and error positions ---
    bad = json_check.validate_text("{'a': 1}", source="bad")
    _check(bad["valid"] is False and bad["status"] == "invalid",
           "single quotes invalid")
    _check(bad["top_level_kind"] == "invalid", "bad kind")
    _check(bad["error"]["line"] == 1 and bad["error"]["column"] == 2
           and bad["error"]["pos"] == 1, "bad position line/col/pos")
    _check(isinstance(bad["error"]["message"], str)
           and bad["error"]["message"], "bad message present")

    empty = json_check.validate_text("", source="empty")
    _check(empty["valid"] is False and empty["error"]["line"] == 1
           and empty["error"]["column"] == 1
           and empty["error"]["pos"] == 0, "empty invalid at 1:1 pos 0")

    multi = json_check.validate_text("[1,\n2,]", source="multi")
    _check(multi["valid"] is False and multi["error"]["line"] == 2,
           "trailing comma errors on line 2")

    # --- runtime fixtures inside this folder ---
    root = Path(__file__).parent
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        good = Path(tmp) / "good.json"
        good.write_text('{"x": [true, null]}', encoding="utf-8")
        badf = Path(tmp) / "bad.json"
        badf.write_text("[1, 2", encoding="utf-8")
        binf = Path(tmp) / "bin.json"
        binf.write_bytes(b"\xff\xfe")
        missing = Path(tmp) / "missing.json"

        code, out = _run_main([str(good)])
        _check(code == 0 and "valid (object, dict)" in out,
               "file valid exit 0")

        code, out = _run_main([str(badf)])
        _check(code == 1 and "invalid at line 1" in out,
               "file invalid exit 1 with position")

        code, out = _run_main([str(good), str(badf)])
        _check(code == 1 and out.count("\n") == 2,
               "mixed files exit 1, one line each")

        code, out = _run_main([str(missing)])
        _check(code == 2 and "missing" in out, "missing file exit 2")

        code, out = _run_main([str(binf)])
        _check(code == 1 and "invalid UTF-8" in out,
               "non-UTF-8 file exit 1")

        # --json: sorted keys, parseable, exact payload values
        code, out = _run_main(["--json", str(good)])
        _check(code == 0, "--json valid exit 0")
        payload = json.loads(out)
        _check(payload["count"] == 1 and payload["valid"] is True
               and payload["exit_code"] == 0, "--json payload values")
        _check(out == json.dumps(payload, sort_keys=True, indent=2) + "\n",
               "--json output has sorted keys")
        _check(payload["results"][0]["top_level_kind"] == "object",
               "--json result kind")

        code, out = _run_main(["--json", str(badf)])
        payload = json.loads(out)
        _check(code == 1 and payload["valid"] is False
               and payload["results"][0]["error"]["line"] == 1,
               "--json invalid exit 1 with error line")

        code, out = _run_main(["--json", str(missing)])
        _check(code == 2 and json.loads(out)["exit_code"] == 2,
               "--json missing exit 2")

        # bad arguments: argparse exits 2
        try:
            _run_main(["--nope"])
        except SystemExit as exc:
            _check(exc.code == 2, "bad args exit 2")
        else:
            raise AssertionError("bad args should raise SystemExit")

    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_tests())
