# path-traversal-check

opportunity: none

Stdlib-only, no-network checker that decides whether candidate paths stay
inside a root directory, lexically (no candidate file is opened and symlinks
are not followed).

## Usage

```sh
cd tools/path-traversal-check
python3 path_traversal_check.py ROOT CANDIDATE...
python3 path_traversal_check.py --json ROOT CANDIDATE...
```

Each candidate is split on `/` and `\\`, `.` segments are dropped, and `..`
segments pop the previous segment. A candidate is **rejected** when it is
empty, contains a NUL byte, is absolute (`/…`, `\\share\…`, `C:\…`, `C:/…`),
or any `..` would climb above the root. Accepted candidates are reported
with their normalized relative path; the root itself is reported as `.`.

Text output, one line per candidate:

```
ok a/b -> a/b
reject ../x: escapes root via ..
```

`--json` prints a single sorted-keys line, e.g.
`{"ok": false, "results": [{"candidate": "a/b", "ok": true, "path": "a/b", "reason": null}], "root": "ROOT"}`.

Library use: `from path_traversal_check import normalize_candidate, check_candidates`.

## Exit codes

- `0` — every candidate is safe (vacuously true with no candidates).
- `1` — at least one candidate was rejected.
- `2` — bad arguments, or the root is missing/not a directory; stdout is
  empty and the error is on stderr.

## Verification

```sh
cd tools/path-traversal-check && python3 self_test.py
```

The self-test blocks sockets, builds its root fixtures in a temporary
directory inside this folder, and asserts library, text, JSON, and
exit 0/1/2 cases.

## Untested areas

- Symlink resolution and hard links: normalization is lexical, so a symlink
  inside the root pointing outside is **not** detected.
- Real Windows-host path semantics (drive-relative `C:x`, `~`, environment
  variables) beyond the absolute-path patterns listed above.
- Case sensitivity, non-UTF-8 filenames, trailing-slash edge cases beyond
  the covered ones, and TOCTOU races between checking and use.
- Very long paths and permission errors on the root.

## Recorded run

No run has yet been recorded for these bytes. No pass is claimed. Left for
the owner: run the verification command above and record its exact
stdout and exit code here.
