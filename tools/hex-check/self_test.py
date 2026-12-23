"""Self-test for hex_check. Run: python3 self_test.py

Direct import only; fixtures are created at run time inside this
folder via TemporaryDirectory(dir=<this folder>).
"""
import contextlib
import io
import json
import tempfile
from pathlib import Path

import hex_check

CHECKS = []


def check(name, condition):
    CHECKS.append((name, bool(condition)))
    if not condition:
        raise AssertionError(f"check failed: {name}")


def run_main(argv):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = hex_check.main(argv)
    return code, buffer.getvalue()


def main():
    here = Path(__file__).parent
    result = hex_check.validate_lines(["0xAB", "cd", "", "  ", "EF"])
    check("valid lines pass", result["valid"] is True)
    check("valid count", result["valid_count"] == 3)
    check("total nonblank", result["total_nonblank"] == 3)
    check("blank lines skipped", result["invalid"] == [] and result["duplicates"] == [])

    result = hex_check.validate_lines(["abc", "zz", "0x", "a b", "12 34", "0x1"])
    check("invalid lines fail", result["valid"] is False)
    check("invalid count", len(result["invalid"]) == 6)
    check("odd length reason", result["invalid"][0]["reason"] == "odd-length hex string")
    check("bad char reason", result["invalid"][1]["reason"] == "invalid hex characters")
    check("empty reason", result["invalid"][2]["reason"] == "empty hex string")
    check("whitespace reason", result["invalid"][3]["reason"] == "contains whitespace")
    check("invalid line numbers", [i["line"] for i in result["invalid"]] == [1, 2, 3, 4, 5, 6])

    result = hex_check.validate_lines(["AB", "0xab", "Ab", "CD"])
    check("duplicates fail", result["valid"] is False)
    check("duplicate count", len(result["duplicates"]) == 2)
    check("duplicate first line", result["duplicates"][0]["first_line"] == 1)
    check("duplicate normalised", result["duplicates"][0]["normalized"] == "ab")
    check("first occurrence kept", result["valid_count"] == 2)

    with tempfile.TemporaryDirectory(dir=str(here)) as tmp:
        good = Path(tmp) / "good.txt"
        good.write_text("00FF\n0x10\n\n", encoding="utf-8")
        bad = Path(tmp) / "bad.txt"
        bad.write_text("123\nGG\n00FF\n00ff\n", encoding="utf-8")
        code, out = run_main([str(good)])
        check("file valid exit 0", code == 0)
        check("file valid output", "valid: 2 valid" in out)
        code, out = run_main(["--json", str(bad)])
        check("file invalid exit 1", code == 1)
        parsed = json.loads(out)
        check("json valid flag", parsed["valid"] is False)
        check("json invalid count", len(parsed["invalid"]) == 2)
        check("json duplicate count", len(parsed["duplicates"]) == 1)
        check("json sorted keys", list(parsed.keys()) == sorted(parsed.keys()))
        code, out = run_main([str(Path(tmp) / "missing.txt")])
        check("missing file exit 2", code == 2)
        check("missing file no traceback", "Traceback" not in out and "error:" in out)
        code, out = run_main([str(good), str(bad)])
        check("multiple files exit 1", code == 1)

    try:
        with contextlib.redirect_stdout(io.StringIO()):
            hex_check.main(["--no-such-option"])
        check("bad args raise SystemExit", False)
    except SystemExit as exc:
        check("bad args exit 2", exc.code == 2)

    print(f"self_test: {len(CHECKS)} checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
