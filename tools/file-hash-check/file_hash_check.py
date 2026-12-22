"""Compute file hashes (SHA-256 default; MD5/SHA-1 optional). Stdlib only."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

CHUNK = 65536
ALGOS = ("sha256", "md5", "sha1")


def compute_hash(path, algo):
    digest = hashlib.new(algo)
    with Path(path).open("rb") as handle:
        while True:
            chunk = handle.read(CHUNK)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def valid_expected(value, algo):
    size = hashlib.new(algo).digest_size * 2
    return bool(re.fullmatch(r"[0-9a-fA-F]+", value)) and len(value) == size


def parse_args(argv):
    parser = argparse.ArgumentParser(prog="file_hash_check.py", description="Compute file hashes.")
    parser.add_argument("files", nargs="*", help="files to hash")
    parser.add_argument("--algo", action="append", choices=ALGOS, default=None, help="hash algorithm; repeatable, default sha256")
    parser.add_argument("--expected", default=None, help="expected hex hash; requires exactly one file")
    parser.add_argument("--manifest", default=None, help="file with '<hash>  <path>' lines")
    parser.add_argument("--json", action="store_true", help="print JSON with sorted keys")
    return parser.parse_args(argv)


def load_manifest(path):
    entries = []
    text = Path(path).read_text(encoding="utf-8")
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split(None, 1)
        if len(parts) != 2:
            raise ValueError("bad manifest line: " + line)
        entries.append((parts[1].strip().lstrip("*"), parts[0].strip()))
    return entries


def main(argv=None):
    args = parse_args(argv)
    algos = args.algo if args.algo else ["sha256"]
    entries = []
    try:
        if args.manifest:
            if args.files:
                raise ValueError("--manifest cannot be combined with file arguments")
            entries = load_manifest(args.manifest)
        else:
            entries = [(name, None) for name in args.files]
        if args.expected is not None:
            if args.manifest or len(entries) != 1:
                raise ValueError("--expected requires exactly one file")
            entries = [(entries[0][0], args.expected)]
        if not entries:
            raise ValueError("no files given")
        for _name, expected in entries:
            if expected is not None and not valid_expected(expected, algos[0]):
                raise ValueError("bad expected hash for " + algos[0])
    except (OSError, ValueError) as exc:
        if args.json:
            print(json.dumps({"error": str(exc), "ok": False}, sort_keys=True))
        else:
            print("error: " + str(exc), file=sys.stderr)
        return 2
    results = []
    overall_ok = True
    for name, expected in entries:
        try:
            hashes = {algo: compute_hash(name, algo) for algo in algos}
        except OSError as exc:
            if args.json:
                print(json.dumps({"error": str(exc), "ok": False}, sort_keys=True))
            else:
                print("error: " + str(exc), file=sys.stderr)
            return 2
        if expected is None:
            match = None
            ok = True
        else:
            match = hashes[algos[0]].lower() == expected.lower()
            ok = match
        if not ok:
            overall_ok = False
        results.append({"hashes": hashes, "match": match, "ok": ok, "path": name})
    payload = {"algos": algos, "files": results, "ok": overall_ok}
    if args.json:
        print(json.dumps(payload, sort_keys=True))
    else:
        for item in results:
            rendered = ",".join(algo + "=" + item["hashes"][algo] for algo in algos)
            suffix = ""
            if item["match"] is True:
                suffix = "  OK"
            elif item["match"] is False:
                suffix = "  FAILED"
            print(rendered + "  " + item["path"] + suffix)
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
