#!/usr/bin/env python3
"""status-note: honest status note from a tools/ listing.
Usage: python3 status_note.py [--root PATH] [--log PATH] [--strict]
Default root: parent tools dir of this folder. --log PATH appends
that file's exact contents in the evidence section (e.g. a captured
self-test log) before the summary. Prints Markdown: exact sorted
folder listing first, then summary of has_self_test_py per folder
and a flag for folders whose self_test.py exists but whose
README.md does not mention it.
--strict: after printing the note, exit 1 when any child folder
lacks self_test.py or fails the README-mention check; exit 0 when
every folder passes (including an empty root). Without --strict,
exit 0 on success (incl. empty root). Exit 2 on missing/non-dir
root, missing log, or bad args (stderr, empty stdout). Stdlib only."""
import json, os, sys

def scan(root):
    if not os.path.isdir(root):
        raise ValueError("root is not a directory: %r" % root)
    entries = []
    for name in sorted(os.listdir(root)):
        p = os.path.join(root, name)
        if not os.path.isdir(p):
            continue
        files = sorted(f for f in os.listdir(p) if os.path.isfile(os.path.join(p, f)))
        has_st = "self_test.py" in files
        has_rm = "README.md" in files
        mentions = False
        if has_rm:
            try:
                with open(os.path.join(p, "README.md"), encoding="utf-8", errors="replace") as fh:
                    mentions = "self_test.py" in fh.read()
            except OSError:
                mentions = False
        entries.append({"name": name, "files": files,
                        "has_self_test_py": has_st,
                        "has_readme": has_rm,
                        "readme_mentions_self_test": mentions,
                        "self_test_not_mentioned_in_readme": bool(has_st and not mentions)})
    return entries

def listing_lines(entries):
    lines = []
    for e in entries:
        lines.append("- %s/: %s" % (e["name"], ", ".join(e["files"]) if e["files"] else "(no files)"))
    return lines or ["(no child folders)"]

def flagged(entries):
    return [e["name"] for e in sorted(entries, key=lambda x: x["name"]) if e.get("self_test_not_mentioned_in_readme")]

def strict_failures(entries):
    """Names (sorted) failing strict mode: no self_test.py, or
    self_test.py present but not mentioned in README."""
    out = []
    for e in sorted(entries, key=lambda x: x["name"]):
        if not e.get("has_self_test_py") or e.get("self_test_not_mentioned_in_readme"):
            out.append(e["name"])
    return out

def strict_ok(entries):
    return not strict_failures(entries)

# Aliases for callers preferring audit wording.
strict_audit = strict_failures

def make_note(root, entries, log_text=None):
    entries = sorted(entries, key=lambda x: x["name"])
    out = ["# Tools status note", "",
           "## Exact folder listing", "", "Root: %s" % root, ""]
    out += listing_lines(entries)
    out += ["", "Machine-readable listing (sorted):", "",
            json.dumps(entries, sort_keys=True), ""]
    if log_text is not None:
        out += ["## Self-test log (verbatim, before status)", "", log_text.rstrip("\n"), ""]
    have = [e["name"] for e in entries if e["has_self_test_py"]]
    lack = [e["name"] for e in entries if not e["has_self_test_py"]]
    flag = flagged(entries)
    out += ["## Summary", "",
            "- total_folders: %d" % len(entries),
            "- with_committed_self_test_py: %s" % (", ".join(have) if have else "(none)"),
            "- without_committed_self_test_py: %s" % (", ".join(lack) if lack else "(none)"),
            "- self_test_not_mentioned_in_readme: %s" % (", ".join(flag) if flag else "(none)"),
            "- Note: presence of self_test.py is file presence only;",
            "  a passed run must be read from the log/host result above,",
            "  not inferred from the filename alone. A folder is flagged",
            "  when self_test.py exists but README.md is absent or does",
            "  not contain the literal text 'self_test.py'.", ""]
    return "\n".join(out)

def default_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def parse(argv):
    root = None; log = None; strict = False; i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--root":
            if i + 1 >= len(argv): raise ValueError("--root requires a value")
            root = argv[i+1]; i += 2
        elif a.startswith("--root="):
            root = a[7:]; i += 1
            if not root: raise ValueError("--root requires a value")
        elif a == "--log":
            if i + 1 >= len(argv): raise ValueError("--log requires a value")
            log = argv[i+1]; i += 2
        elif a.startswith("--log="):
            log = a[6:]; i += 1
            if not log: raise ValueError("--log requires a value")
        elif a == "--strict":
            strict = True; i += 1
        else:
            raise ValueError("unknown argument: %r" % a)
    return root, log, strict

def main(argv):
    try:
        root, log, strict = parse(argv[1:])
        r = root if root is not None else default_root()
        entries = scan(r)
        log_text = None
        if log is not None:
            with open(log, encoding="utf-8") as f: log_text = f.read()
    except (ValueError, OSError) as e:
        sys.stderr.write(str(e) + "\n"); return 2
    sys.stdout.write(make_note(r, entries, log_text))
    if strict:
        return 0 if strict_ok(entries) else 1
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
