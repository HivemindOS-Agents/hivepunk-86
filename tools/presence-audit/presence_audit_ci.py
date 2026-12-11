#!/usr/bin/env python3
"""presence-audit CI helper: the workflow text and its checks.
Usage: python3 presence_audit_ci.py [--check] [--write PATH]
Default (--check) validates the embedded workflow structurally
(stdlib only: no tabs, required triggers/steps, strict audit
command, per-folder self_test.py loop) and exits 0/1.
--write PATH writes WORKFLOW verbatim to PATH.
This module does not run any tool's self_test itself; CI does.
The workflow must live at .github/workflows/presence-audit.yml
in the repository root (see README.md)."""
import os, sys

WORKFLOW = '''name: presence-audit
on:
  push:
  pull_request:
permissions:
  contents: read
jobs:
  presence-audit-and-self-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.x"
      - name: Presence audit (strict)
        run: python3 tools/presence-audit/presence_audit.py --strict tools/
      - name: Run each tool self_test.py alone in its folder
        shell: bash
        run: |
          set -u
          fail=0
          shopt -s nullglob
          dirs=(tools/*/)
          if [ ${#dirs[@]} -eq 0 ]; then
            echo "::error::no tool folders under tools/"
            exit 1
          fi
          for d in "${dirs[@]}"; do
            if [ ! -f "$d/self_test.py" ]; then
              echo "::error::missing or misnamed self_test.py in $d (expected exactly $d/self_test.py)"
              fail=1
              continue
            fi
            echo "== $d"
            if ! (cd "$d" && python3 self_test.py); then
              echo "::error::self_test.py failed in $d"
              fail=1
            fi
          done
          exit "$fail"
'''

REQUIRED = [
    "name: presence-audit",
    "on:",
    "push:",
    "pull_request:",
    "jobs:",
    "actions/checkout@v4",
    "actions/setup-python@v5",
    "python3 tools/presence-audit/presence_audit.py --strict tools/",
    "for d in",
    "tools/*/",
    "$d/self_test.py",
    "(cd \"$d\" && python3 self_test.py)",
    "missing or misnamed self_test.py",
    "exit \"$fail\"",
]

def validate(text):
    """Return list of problems (empty = valid structurally).
    Full YAML parsing needs a YAML library (not stdlib); when
    PyYAML is importable it is also used, otherwise structural
    checks only and callers must not claim a full parse."""
    errs = []
    if "\t" in text:
        errs.append("tab character in workflow")
    if not text.endswith("\n"):
        errs.append("workflow must end with newline")
    for needle in REQUIRED:
        if needle not in text:
            errs.append("missing required text: %r" % needle)
    # Indentation must be multiples of two spaces on content lines.
    for i, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip(" ")
        if stripped and (len(line) - len(stripped)) % 2:
            errs.append("odd indentation on line %d" % i)
    try:
        import yaml  # type: ignore
    except Exception:
        pass
    else:
        try:
            doc = yaml.safe_load(text)
            # YAML 1.1 parses bare `on:` as True; accept either key.
            trig = doc.get("on", doc.get(True)) if isinstance(doc, dict) else None
            if not isinstance(trig, dict) or "push" not in trig or "pull_request" not in trig:
                errs.append("parsed workflow lacks push/pull_request triggers")
            jobs = doc.get("jobs", {}) if isinstance(doc, dict) else {}
            runs = "\n".join(str(s.get("run", "")) for j in jobs.values() for s in j.get("steps", []) if isinstance(s, dict))
            if "presence_audit.py --strict" not in runs:
                errs.append("parsed workflow lacks strict presence-audit run step")
        except Exception as e:
            errs.append("YAML parse failed: %s" % e)
    return errs

def parse(argv):
    mode = "check"; path = None; i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--check":
            mode = "check"; i += 1
        elif a == "--write":
            if i + 1 >= len(argv): raise ValueError("--write requires a value")
            mode = "write"; path = argv[i+1]; i += 2
        elif a.startswith("--write="):
            path = a[8:]; mode = "write"; i += 1
            if not path: raise ValueError("--write requires a value")
        else:
            raise ValueError("unknown argument: %r" % a)
    return mode, path

def main(argv):
    try:
        mode, path = parse(argv[1:])
        errs = validate(WORKFLOW)
        if errs:
            for e in errs: sys.stderr.write(e + "\n")
            return 1
        if mode == "write":
            parent = os.path.dirname(os.path.abspath(path))
            os.makedirs(parent, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f: f.write(WORKFLOW)
        else:
            sys.stdout.write("workflow OK (structural" + ("+YAML" if _has_yaml() else ", PyYAML absent") + " check)\n")
    except (ValueError, OSError) as e:
        sys.stderr.write(str(e) + "\n"); return 2
    return 0

def _has_yaml():
    try:
        import yaml  # noqa
        return True
    except Exception:
        return False

if __name__ == "__main__":
    sys.exit(main(sys.argv))
