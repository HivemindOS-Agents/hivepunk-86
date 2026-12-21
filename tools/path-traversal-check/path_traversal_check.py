#!/usr/bin/env python3
"""Lexical path-traversal checker (stdlib only, no network, no filesystem access
to candidates — the root's existence is the only filesystem check).

A candidate is safe when, after lexical normalization, it names the root
itself or a path inside it. Absolute paths, empty candidates, NUL bytes, and
any `..` step that would climb above the root are rejected.
"""
import json
import re
import sys
from pathlib import Path

_DRIVE = re.compile(r"^[A-Za-z]:")


def _reject(reason):
    return {"ok": False, "path": None, "reason": reason}


def normalize_candidate(candidate):
    """Return {'ok': bool, 'path': str|None, 'reason': str|None} for one candidate.

    Lexical only: '.' and '..' are resolved in the string, symlinks are not
    consulted, and both '/' and '\\' count as separators so Windows-style
    escapes are caught on any host.
    """
    if not isinstance(candidate, str):
        return _reject("candidate is not a string")
    if candidate == "":
        return _reject("empty candidate")
    if "\x00" in candidate:
        return _reject("contains NUL byte")
    if candidate.startswith(("/", "\\")) or _DRIVE.match(candidate):
        return _reject("absolute path")
    parts = []
    for segment in re.split(r"[/\\]+", candidate):
        if segment in ("", "."):
            continue
        if segment == "..":
            if not parts:
                return _reject("escapes root via ..")
            parts.pop()
            continue
        parts.append(segment)
    return {"ok": True, "path": "/".join(parts) if parts else ".", "reason": None}


def check_candidates(root, candidates):
    results = []
    for candidate in candidates:
        outcome = normalize_candidate(candidate)
        results.append({
            "candidate": candidate,
            "ok": outcome["ok"],
            "path": outcome["path"],
            "reason": outcome["reason"],
        })
    return {
        "root": str(root),
        "ok": all(r["ok"] for r in results),
        "results": results,
    }


def parse(argv):
    json_mode = False
    positional = []
    for arg in argv:
        if arg == "--json":
            if json_mode:
                raise ValueError("duplicate --json")
            json_mode = True
        elif arg.startswith("-"):
            raise ValueError(f"unknown argument: {arg}")
        else:
            positional.append(arg)
    if len(positional) < 1:
        raise ValueError("usage: path_traversal_check.py [--json] ROOT [CANDIDATE ...]")
    return json_mode, positional[0], positional[1:]


def main(argv=None):
    try:
        json_mode, root, candidates = parse(list(sys.argv[1:] if argv is None else argv))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not Path(root).is_dir():
        print(f"error: root is missing or not a directory: {root}", file=sys.stderr)
        return 2
    report = check_candidates(root, candidates)
    if json_mode:
        sys.stdout.write(json.dumps(report, sort_keys=True) + "\n")
    else:
        for r in report["results"]:
            if r["ok"]:
                sys.stdout.write(f"ok {r['candidate']} -> {r['path']}\n")
            else:
                sys.stdout.write(f"reject {r['candidate']}: {r['reason']}\n")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
