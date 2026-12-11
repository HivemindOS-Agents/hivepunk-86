#!/usr/bin/env python3
"""Verify (and optionally sync) a deployed CI workflow copy.
Usage: python3 workflow_sync_check.py [--source PATH] [--dest PATH] [--sync] [--json] [--quiet] [--diff]
Defaults derive the repo root from this file's location:
  source = <root>/tools/presence-audit/presence-audit.yml
  dest   = <root>/.github/workflows/presence-audit.yml
Exit 0 = source and dest are both byte-identical to the embedded
validated workflow (or --sync wrote dest from a matching source).
Exit 1 = missing file or byte mismatch (stdout still printed for
plain checks; --sync refusal prints nothing to stdout, even with --json/--diff).
Exit 2 = bad arguments / unreadable explicit paths, empty stdout.
--json changes plain-check and successful-sync stdout to one JSON
object; exit codes are unchanged. --quiet suppresses stdout on
success (plain or --json); failures still print as usual, except
sync refusal which stays silent on stdout. --diff on a plain check
adds a unified diff of source vs dest when both files exist and
differ (in JSON, a "diff" field: the diff text, or "" when there
is nothing to diff); on match there is no diff content. A missing
side has no diff. Successful --sync has no diff (files then match).
Stdlib only, no network, stdin never read."""
import difflib, json, os, sys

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

def repo_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def default_paths(root=None):
    root = root or repo_root()
    return (os.path.join(root, "tools", "presence-audit", "presence-audit.yml"),
            os.path.join(root, ".github", "workflows", "presence-audit.yml"))

def _read(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError):
        raise

def check_texts(source_text, dest_text, embedded=WORKFLOW):
    def state(text):
        if text is None:
            return "missing"
        return "match" if text == embedded else "mismatch"
    return {"source": state(source_text), "dest": state(dest_text),
            "embedded_valid": "\t" not in embedded and embedded.endswith("\n")
            and "presence_audit.py --strict" in embedded
            and '(cd "$d" && python3 self_test.py)' in embedded}

def check_files(source, dest, embedded=WORKFLOW):
    return check_texts(_read(source), _read(dest), embedded)

def unified_diff_text(source_text, dest_text, source_path="source", dest_path="dest"):
    """Unified diff source->dest, or "" if either is missing or texts are equal."""
    if source_text is None or dest_text is None or source_text == dest_text:
        return ""
    diff = "".join(difflib.unified_diff(
        source_text.splitlines(keepends=True),
        dest_text.splitlines(keepends=True),
        fromfile=source_path, tofile=dest_path))
    if diff and not diff.endswith("\n"):
        diff += "\n"
    return diff

def sync(source, dest, embedded=WORKFLOW):
    text = _read(source)
    if text is None or text != embedded:
        return False
    parent = os.path.dirname(os.path.abspath(dest))
    os.makedirs(parent, exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return True

def parse(argv):
    source = None; dest = None; do_sync = False; as_json = False; quiet = False; do_diff = False; i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--sync":
            do_sync = True; i += 1
        elif a == "--json":
            as_json = True; i += 1
        elif a == "--quiet":
            quiet = True; i += 1
        elif a == "--diff":
            do_diff = True; i += 1
        elif a == "--source":
            if i + 1 >= len(argv): raise ValueError("--source requires a value")
            source = argv[i+1]; i += 2
        elif a.startswith("--source="):
            source = a[9:]; i += 1
            if not source: raise ValueError("--source requires a value")
        elif a == "--dest":
            if i + 1 >= len(argv): raise ValueError("--dest requires a value")
            dest = argv[i+1]; i += 2
        elif a.startswith("--dest="):
            dest = a[7:]; i += 1
            if not dest: raise ValueError("--dest requires a value")
        elif a.startswith("--sync="):
            raise ValueError("--sync takes no value")
        elif a.startswith("--json="):
            raise ValueError("--json takes no value")
        elif a.startswith("--quiet="):
            raise ValueError("--quiet takes no value")
        elif a.startswith("--diff="):
            raise ValueError("--diff takes no value")
        else:
            raise ValueError("unknown argument: %r" % a)
    return source, dest, do_sync, as_json, quiet, do_diff

def main(argv):
    try:
        source, dest, do_sync, as_json, quiet, do_diff = parse(argv[1:])
    except ValueError as e:
        sys.stderr.write(str(e) + "\n"); return 2
    d_source, d_dest = default_paths()
    source = source or d_source; dest = dest or d_dest
    try:
        if do_sync:
            if not sync(source, dest):
                sys.stderr.write("refusing to sync: source missing or differs from embedded workflow\n")
                return 1
            if quiet:
                pass
            elif as_json:
                payload = {"synced": True, "source": "match", "dest": "match", "embedded_valid": True, "source_path": source, "dest_path": dest}
                if do_diff:
                    payload["diff"] = ""
                sys.stdout.write(json.dumps(payload, sort_keys=True) + "\n")
            else:
                sys.stdout.write("synced %s -> %s (byte-identical to embedded)\n" % (source, dest))
            return 0
        result = check_files(source, dest)
        diff_text = unified_diff_text(_read(source), _read(dest), source, dest) if do_diff else ""
    except (OSError, UnicodeDecodeError) as e:
        sys.stderr.write(str(e) + "\n"); return 2
    ok = result["source"] == "match" and result["dest"] == "match" and result["embedded_valid"]
    if quiet and ok:
        pass
    elif as_json:
        payload = {"source": result["source"], "dest": result["dest"], "embedded_valid": result["embedded_valid"], "ok": ok, "source_path": source, "dest_path": dest}
        if do_diff:
            payload["diff"] = diff_text
        sys.stdout.write(json.dumps(payload, sort_keys=True) + "\n")
    else:
        sys.stdout.write("source=%s dest=%s embedded_valid=%s source_path=%s dest_path=%s\n" % (result["source"], result["dest"], result["embedded_valid"], source, dest))
        if diff_text:
            sys.stdout.write(diff_text)
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
