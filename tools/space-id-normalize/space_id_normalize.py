#!/usr/bin/env python3
"""space-id-normalize: normalize a space/component id offline.
Usage: python3 space_id_normalize.py [--space-id] VALUE...
       python3 space_id_normalize.py --space-id OWNER/NAME
Rules (component): strip outer whitespace, lowercase, collapse any
run of whitespace/underscore/dot/hyphen/slash to one '-', strip
leading/trailing '-'. Reject (ValueError): non-strings, empty after
stripping, characters outside [a-z0-9] and separators, and results
over 96 chars. With --space-id, exactly one '/' must join two
non-empty components; each is normalized as above.
A standalone '--' is always the end-of-options separator (never a
value), wherever it appears. Exit 0 on success; 2 (stderr only,
empty stdout) on bad args or any invalid value. No network; stdin
never read. Stdlib only."""
import re, sys

MAX_LEN = 96
_SEP_RUN = re.compile(r"[\s_.\-/]+")
_BAD = re.compile(r"[^a-z0-9\s_.\-/]")

def normalize_component(raw):
    if not isinstance(raw, str):
        raise ValueError("id must be a string: %r" % (raw,))
    s = raw.strip().lower()
    if not s:
        raise ValueError("empty id")
    if _BAD.search(s):
        raise ValueError("invalid character in id: %r" % raw)
    out = _SEP_RUN.sub("-", s).strip("-")
    if not out:
        raise ValueError("id has no letters or digits: %r" % raw)
    if len(out) > MAX_LEN:
        raise ValueError("id too long (%d > %d): %r" % (len(out), MAX_LEN, raw))
    return out

# Back-compatible short name.
normalize = normalize_component
normalize_id = normalize_component

def normalize_space_id(raw):
    if not isinstance(raw, str):
        raise ValueError("space id must be a string: %r" % (raw,))
    s = raw.strip()
    if not s:
        raise ValueError("empty space id")
    parts = s.split("/")
    if len(parts) != 2:
        raise ValueError("space id must contain exactly one '/': %r" % raw)
    if not parts[0].strip() or not parts[1].strip():
        raise ValueError("space id parts must be non-empty: %r" % raw)
    return "/".join(normalize_component(p) for p in parts)

def normalize_many(values, space_id=False):
    fn = normalize_space_id if space_id else normalize_component
    return [fn(v) for v in values]

def parse(argv):
    space_id = False; values = []; ended = False; i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--":
            # Standalone '--' is always the separator, never a value:
            # a trailing '--' (even after an earlier '--') must not
            # become a value that fails normalization.
            ended = True
        elif ended:
            values.append(a)
        elif a == "--space-id":
            space_id = True
        elif a.startswith("--"):
            raise ValueError("unknown argument: %r" % a)
        else:
            values.append(a)
        i += 1
    if not values:
        raise ValueError("at least one VALUE is required")
    return space_id, values

def main(argv):
    try:
        space_id, values = parse(argv[1:])
        out = normalize_many(values, space_id=space_id)
    except ValueError as e:
        sys.stderr.write(str(e) + "\n")
        return 2
    sys.stdout.write("".join(v + "\n" for v in out))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
