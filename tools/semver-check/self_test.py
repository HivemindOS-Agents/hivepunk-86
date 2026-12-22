import json
import tempfile
from pathlib import Path

import semver_check

CHECKS = []


def check(name, condition):
    CHECKS.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def main():
    check("valid basic", semver_check.is_valid_semver("1.2.3"))
    check("valid leading v", semver_check.is_valid_semver("v1.2.3"))
    check("valid zero", semver_check.is_valid_semver("0.0.0"))
    check("valid prerelease", semver_check.is_valid_semver("1.0.0-alpha.1"))
    check("valid prerelease hyphen", semver_check.is_valid_semver("1.0.0-x-y-z.-"))
    check("valid build leading zeros", semver_check.is_valid_semver("1.0.0+001.build-1"))
    check("valid prerelease and build", semver_check.is_valid_semver("v2.0.0-rc.1+build.5"))
    check("invalid missing patch", not semver_check.is_valid_semver("1.2"))
    check("invalid leading zero major", not semver_check.is_valid_semver("01.2.3"))
    check("invalid leading zero minor", not semver_check.is_valid_semver("1.02.3"))
    check("invalid extra part", not semver_check.is_valid_semver("1.2.3.4"))
    check("invalid empty prerelease", not semver_check.is_valid_semver("1.2.3-"))
    check("invalid empty prerelease segment", not semver_check.is_valid_semver("1.2.3-alpha..1"))
    check("invalid numeric prerelease leading zero", not semver_check.is_valid_semver("1.2.3-01"))
    check("invalid empty build", not semver_check.is_valid_semver("1.2.3+"))
    check("invalid empty build segment", not semver_check.is_valid_semver("1.2.3+meta..x"))
    check("invalid bad char", not semver_check.is_valid_semver("1.2.3-alpha_beta"))
    check("invalid space inside", not semver_check.is_valid_semver("1.2.3 alpha"))
    check("invalid empty", not semver_check.is_valid_semver(""))
    result = semver_check.validate_text("1.2.3\n\nv2.0.0-rc.1+build\n", "sample")
    check("validate valid text", result["valid"] and result["count"] == 2 and result["versions"] == ["1.2.3", "2.0.0-rc.1+build"])
    result = semver_check.validate_text("1.2.3\n01.2.3\n1.2.3\nv1.2.3\n\n", "sample")
    kinds = [err["type"] for err in result["errors"]]
    lines = [err["line"] for err in result["errors"]]
    check("validate invalid and duplicates with lines", not result["valid"] and kinds == ["invalid", "duplicate", "duplicate"] and lines == [2, 3, 4])
    result = semver_check.validate_text("\n\n", "sample")
    check("validate empty input invalid", not result["valid"] and result["count"] == 0)
    check("json sorted keys", json.dumps(semver_check.validate_text("1.0.0", "s"), sort_keys=True).startswith("{\"count\""))
    with tempfile.TemporaryDirectory(dir=".") as tmp:
        good = Path(tmp) / "good.txt"
        bad = Path(tmp) / "bad.txt"
        good.write_text("1.2.3\nv1.2.4-alpha+001\n", encoding="utf-8")
        bad.write_text("1.2.3\n1.2\n1.2.3\n", encoding="utf-8")
        check("main valid file exit 0", semver_check.main([str(good)]) == 0)
        check("main invalid file exit 1", semver_check.main([str(bad)]) == 1)
        check("main missing file exit 2", semver_check.main([str(Path(tmp) / "missing.txt")]) == 2)
        check("main bad args exit 2", semver_check.main(["--no-such-flag"]) == 2)
        check("main json valid exit 0", semver_check.main(["--json", str(good)]) == 0)
    failed = [name for name, ok in CHECKS if not ok]
    print(str(len(CHECKS) - len(failed)) + "/" + str(len(CHECKS)) + " checks passed")
    if failed:
        print("failed: " + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
