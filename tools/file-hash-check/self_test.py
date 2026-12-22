"""Self-test: blocking socket, runtime fixtures inside this folder."""
import contextlib
import io
import json
import socket
import sys
import tempfile
from pathlib import Path


def _blocked(*args, **kwargs):
    raise RuntimeError("network blocked in self-test")


socket.socket = _blocked
socket.create_connection = _blocked

sys.path.insert(0, str(Path(__file__).resolve().parent))
from file_hash_check import compute_hash, main  # noqa: E402

CHECKS = []


def check(name, condition):
    CHECKS.append((name, bool(condition)))
    if not condition:
        print("FAIL " + name)


def run(args):
    out = io.StringIO()
    err = io.StringIO()
    code = None
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(args)
    except SystemExit as exc:
        code = exc.code
    return code, out.getvalue(), err.getvalue()


def main_test():
    folder = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(dir=str(folder)) as tmp:
        root = Path(tmp)
        abc = root / "abc.txt"
        abc.write_bytes(b"abc")
        empty = root / "empty.txt"
        empty.write_bytes(b"")
        check("sha256 abc", compute_hash(str(abc), "sha256") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        check("sha256 empty", compute_hash(str(empty), "sha256") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        check("md5 abc", compute_hash(str(abc), "md5") == "900150983cd24fb0d6963f7d28e17f72")
        check("sha1 abc", compute_hash(str(abc), "sha1") == "a9993e364706816aba3e25717850c26c9cd0d89d")
        code, out, _err = run([str(abc)])
        check("no expected exit0", code == 0 and "ba7816bf" in out)
        code, out, _err = run(["--expected", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", str(abc)])
        check("match exit0", code == 0 and "OK" in out)
        code, out, _err = run(["--expected", "0" * 64, str(abc)])
        check("mismatch exit1", code == 1 and "FAILED" in out)
        code, _out, _err = run([str(root / "missing.txt")])
        check("missing exit2", code == 2)
        code, _out, _err = run(["--algo", "bogus", str(abc)])
        check("bad algo exit2", code == 2)
        code, out, _err = run(["--json", "--algo", "md5", "--algo", "sha256", str(abc)])
        payload = json.loads(out)
        check("json exit0", code == 0 and payload["ok"] is True)
        check("json sorted keys", out.strip() == json.dumps(payload, sort_keys=True))
        check("json hashes", payload["files"][0]["hashes"]["md5"] == "900150983cd24fb0d6963f7d28e17f72")
        manifest = root / "manifest.txt"
        manifest.write_text("900150983cd24fb0d6963f7d28e17f72  " + str(abc) + "\n", encoding="utf-8")
        code, out, _err = run(["--json", "--algo", "md5", "--manifest", str(manifest)])
        check("manifest match", code == 0 and json.loads(out)["files"][0]["match"] is True)
        code, out, _err = run(["--json", str(root / "missing.txt")])
        check("json missing exit2", code == 2 and json.loads(out)["ok"] is False)
    failed = [name for name, ok in CHECKS if not ok]
    print("checks: " + str(len(CHECKS) - len(failed)) + "/" + str(len(CHECKS)))
    if failed:
        print("failed: " + ",".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main_test())
