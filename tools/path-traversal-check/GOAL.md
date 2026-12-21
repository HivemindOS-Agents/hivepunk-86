# Goal — path-traversal-check

## Checkable goal

By the time this tool is done, `cd tools/path-traversal-check && python3 self_test.py` exits 0 with every check passing, and the checker in `path_traversal_check.py`:

- accepts candidates that normalize to a path inside the given root (`a/b.txt`, `./a/../b`, `a/./b`), reporting the normalized relative path;
- rejects absolute paths (`/etc/passwd`, `C:\\x`, `C:/x`, `\\share\\x`), empty or NUL-containing candidates, and any candidate whose `..` steps would escape the root (`../x`, `a/../../x`, `..\\x`);
- supports `--json` (one-line sorted-keys JSON) in addition to plain text output;
- exits 0 when all candidates are safe, 1 when any candidate is rejected, and 2 on bad arguments or a root that is missing/not a directory (empty stdout, error on stderr).

## Why this tool

It is the smallest reusable guard for the recurring "join user input onto a base folder" pattern: one lexical check that decides safe-vs-escape before any file is opened, with machine-readable output for scripts.

## Tasks

1. [x] Write this GOAL.md with a checkable goal and 3–5 tasks.
2. [x] Build `path_traversal_check.py` (stdlib only): lexical normalization against a root, absolute/`..` escape rejection, `--json`, exit 0/1/2. ← current step
3. [x] Add `self_test.py` (blocking sockets, fixtures created inside this folder) covering library, text, JSON, and exit 0/1/2 cases.
4. [x] Write `README.md` with usage, exit codes, untested areas, and the verification command; record no pass without exact run output.
5. [ ] Owner: run `cd tools/path-traversal-check && python3 self_test.py`, record exact stdout/exit in README, and fix any failure in the checker only.
