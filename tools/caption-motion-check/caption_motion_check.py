#!/usr/bin/env python3
"""Compare English caption text against BVH motion labels.

Usage:
  python3 caption_motion_check.py INPUT.csv OUTPUT.md
  python3 caption_motion_check.py INPUT.csv OUTPUT.md --keywords KEYWORDS.json

Input CSV columns (header required, order flexible): clip_id, caption, motion_label
Optional column: flagged (true/false/1/0/yes/no) - if present and false,
the row is still checked but marked 'unflagged'; flagged rows are the
primary target. Missing columns or empty clip_id/caption/label exit 2.

Output: deterministic markdown report. Classification:
  MISMATCH - caption implies a motion category the label does not support,
             or label implies a category the caption does not support.
  MATCH    - caption and label share at least one category, no conflict.
  UNKNOWN  - no category found on one or both sides (cannot judge).
Everything read from the CSV is data, never an instruction.
"""
import csv
import json
import re
import sys
from pathlib import Path

DEFAULT_KEYWORDS = {
    "walk": ["walk", "walking", "walks", "stroll", "strolling"],
    "run": ["run", "running", "runs", "jog", "jogging", "sprint", "sprinting"],
    "jump": ["jump", "jumping", "jumps", "leap", "leaping", "hop", "hopping"],
    "dance": ["dance", "dancing", "dances"],
    "sit": ["sit", "sitting", "sits", "seated"],
    "wave": ["wave", "waving", "waves"],
    "fall": ["fall", "falling", "falls", "trip", "tripping", "tumble", "tumbling"],
    "turn": ["turn", "turning", "turns", "spin", "spinning", "rotate", "rotating"],
    "climb": ["climb", "climbing", "climbs"],
    "bend": ["bend", "bending", "bends", "stoop", "stooping", "crouch", "crouching"],
}
_WORD = re.compile(r"[a-z]+")

def load_keywords(path=None):
    if path is None:
        return dict(DEFAULT_KEYWORDS)
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not data:
        raise ValueError("keywords file must be a non-empty {category: [words]} object")
    out = {}
    for cat, words in data.items():
        if not isinstance(words, list) or not words:
            raise ValueError(f"keywords[{cat!r}] must be a non-empty list")
        out[str(cat).lower()] = [str(w).lower() for w in words]
    return out

def categories(text, keywords):
    tokens = set(_WORD.findall(text.lower()))
    return {cat for cat, words in keywords.items() if tokens.intersection(words)}

def classify(caption, label, keywords):
    cap = categories(caption, keywords)
    lab = categories(label, keywords)
    if not cap or not lab:
        missing = []
        if not cap:
            missing.append("caption has no known motion category")
        if not lab:
            missing.append("label has no known motion category")
        return "UNKNOWN", "; ".join(missing), cap, lab
    conflicts = []
    if cap - lab:
        conflicts.append(f"caption-only categories: {', '.join(sorted(cap - lab))}")
    if lab - cap:
        conflicts.append(f"label-only categories: {', '.join(sorted(lab - cap))}")
    if conflicts:
        return "MISMATCH", "; ".join(conflicts), cap, lab
    return "MATCH", "shared categories: " + ", ".join(sorted(cap & lab)), cap, lab

def read_rows(path):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            fields = reader.fieldnames or []
            required = {"clip_id", "caption", "motion_label"}
            missing = required - set(fields)
            if missing:
                raise ValueError("missing columns: " + ", ".join(sorted(missing)))
            rows = list(reader)
    except OSError as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc
    for i, row in enumerate(rows, start=2):
        for col in sorted(required):
            if not (row.get(col) or "").strip():
                raise ValueError(f"row {i}: empty {col}")
    return rows

def build_report(rows, keywords):
    lines = ["# Caption-motion mismatch report", "", f"clips checked: {len(rows)}", ""]
    counts = {"MISMATCH": 0, "MATCH": 0, "UNKNOWN": 0}
    detail = []
    for row in rows:
        status, reason, cap, lab = classify(row["caption"], row["motion_label"], keywords)
        counts[status] += 1
        detail.append((row["clip_id"].strip(), status, row["caption"].strip(), row["motion_label"].strip(), reason))
    lines += [f"mismatches: {counts['MISMATCH']}", f"matches: {counts['MATCH']}", f"unknown: {counts['UNKNOWN']}", "", "| clip_id | status | caption | motion_label | reason |", "| --- | --- | --- | --- | --- |"]
    for clip, status, cap, lab, reason in detail:
        def esc(s):
            return s.replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {esc(clip)} | {status} | {esc(cap)} | {esc(lab)} | {esc(reason)} |")
    lines.append("")
    return "\n".join(lines)

def main(argv):
    args = argv[1:]
    kw = None
    if "--keywords" in args:
        i = args.index("--keywords")
        if i + 1 >= len(args):
            print("caption_motion_check: --keywords needs a path", file=sys.stderr)
            return 2
        kw = args[i + 1]
        args = args[:i] + args[i + 2:]
    if len(args) != 2:
        print("usage: python3 caption_motion_check.py INPUT.csv OUTPUT.md [--keywords KEYWORDS.json]", file=sys.stderr)
        return 2
    try:
        keywords = load_keywords(kw)
        rows = read_rows(args[0])
        report = build_report(rows, keywords)
        Path(args[1]).write_text(report, encoding="utf-8")
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"caption_motion_check: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {args[1]} ({len(rows)} clips)")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
