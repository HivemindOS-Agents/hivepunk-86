"""Self-test for utf8_check: direct import, runtime fixtures in this folder."""
import io
import json
import sys
import tempfile
from pathlib import Path

import utf8_check


def check(condition, label):
    if not condition:
        raise AssertionError(label)
    print(f"ok: {label}")


def main():
    folder = Path(__file__).parent
    valid = utf8_check.validate_bytes("caf\u00e9 \U0001f600\n".encode("utf-8"), source="valid")
    check(valid["valid"] is True and valid["bytes"] > 0 and valid["invalid_sequences"] == 0, "valid multibyte")
    check(valid["preview"] == "caf\u00e9 \U0001f600\n", "valid preview")
    empty = utf8_check.validate_bytes(b"", source="empty")
    check(empty["valid"] is True and empty["bytes"] == 0, "empty is valid")
    bad = utf8_check.validate_bytes(b"a\xffb", source="bad")
    check(bad["valid"] is False and bad["invalid_sequences"] == 1, "single invalid byte")
    check(bad["errors"][0]["offset"] == 1 and bad["errors"][0]["end"] == 2, "invalid offset")
    check(bad["preview"] == "a\ufffdb", "replacement-safe preview")
    truncated = utf8_check.validate_bytes(b"\xe2\x82", source="trunc")
    check(truncated["valid"] is False and truncated["invalid_sequences"] == 1, "truncated sequence")
    long_result = utf8_check.validate_bytes(b"x" * 250, source="long")
    check(long_result["preview"].endswith("...") and len(long_result["preview"]) == 203, "preview truncated")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        root = Path(tmp)
        good = root / "good.txt"
        good.write_bytes("hello \u00e9".encode("utf-8"))
        badfile = root / "bad.bin"
        badfile.write_bytes(b"\xfe\xfe")
        check(utf8_check.validate_file(str(good))["valid"] is True, "validate_file valid")
        check(utf8_check.validate_file(str(badfile))["invalid_sequences"] == 2, "validate_file invalid count")
        check(utf8_check.main([str(good)]) == 0, "exit 0 valid file")
        check(utf8_check.main([str(badfile)]) == 1, "exit 1 invalid file")
        check(utf8_check.main([str(root / "missing.txt")]) == 2, "exit 2 missing file")
        check(utf8_check.main([str(good), str(root / "missing.txt")]) == 2, "exit 2 beats valid file")
        old_stdin = sys.stdin
        try:
            sys.stdin = io.TextIOWrapper(io.BytesIO("stdin \u00e9".encode("utf-8")))
            check(utf8_check.main([]) == 0, "exit 0 stdin valid")
            sys.stdin = io.TextIOWrapper(io.BytesIO(b"\xff"))
            check(utf8_check.main(["-"]) == 1, "exit 1 stdin invalid")
        finally:
            sys.stdin = old_stdin
        real_stdout = sys.stdout
        try:
            sys.stdout = io.StringIO()
            code = utf8_check.main(["--json", str(good)])
            out = sys.stdout.getvalue()
        finally:
            sys.stdout = real_stdout
        check(code == 0, "json exit 0")
        parsed = json.loads(out)
        check(out.strip() == json.dumps(parsed, sort_keys=True, ensure_ascii=False), "json sorted keys")
        check(parsed["results"][0]["source"] == str(good), "json source field")
    print("all self-test checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
