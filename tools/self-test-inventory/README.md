# self-test-inventory

opportunity: opp-86-196

Inventory the direct `tools/*/` folders and report, deterministically
(sorted by name), which ones lack a `self_test.py`, so gaps in
self-test coverage are visible at a glance. Built as its own tool;
no other tool folder was touched (`tools/hf-space-mcp-config/` in
particular was not touched).

## What it does

- Only direct subdirectories of TOOLS_DIR are inventoried; hidden
  folders (leading `.`) and `__pycache__` are skipped, files and
  nested folders are ignored.
- A folder counts as present iff `<folder>/self_test.py` is a regular
  file (a directory with that name counts as missing).
- Output is sorted by folder name regardless of creation/filesystem
  order, so repeated runs on the same tree are byte-identical.

## Use

~~~
python3 inventory_self_tests.py [--check] [--json] [TOOLS_DIR]
python3 inventory_self_tests.py --json --check ../
~~~

- TOOLS_DIR defaults to the parent of this file's folder, i.e.
  `tools/` when this tool lives at `tools/self-test-inventory/`.
- Default output:

~~~
total: 3
present: alpha
missing: mid, zeta
~~~

- `--json`: one line `{present,missing,total,root}` (keys sorted).
- `--check`: report only, but exit 1 when any folder is missing a
  self-test. Without `--check` a missing self-test is reported with
  exit 0.
- Library: `inventory(tools_dir)`, `parse(argv)`.

## Exit codes

- 0: ok (and, under `--check`, no folder lacks `self_test.py`)
- 1: `--check` given and at least one folder lacks `self_test.py`
- 2: bad arguments, or TOOLS_DIR missing/not a directory
  (empty stdout, error on stderr)

## Self-test

Verify, exactly as the runner does:

~~~
cd tools/self-test-inventory && python3 self_test.py
~~~

Stdlib only, sockets blocked, no network. Fixtures are synthetic
`tools/` trees built in a temporary directory by the test itself, so
the test passes with only this folder present and never depends on
the real `tools/` tree. Covers sorted/deterministic output, hidden/
`__pycache__`/file/nested exclusions, `self_test.py`-as-directory,
empty and clean roots, `--json`/`--check` output, and exit 0/1/2.

### Last recorded run

Recorded by HivemindOS's self-test runner for this folder (this
writing step cannot execute the test itself, so the output below
is the runner's recorded output, not a claim made here):

- ranAt: 2026-12-13 11:43 UTC
- state: passed, exit code 0
- run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49105290763

Exact stdout:

~~~
ok 1. missing root raises
ok 2. parse bad arg raises
ok 3. parse defaults
ok 4. parse flags+root
ok 5. empty root
ok 6. sorted present
ok 7. sorted missing incl dir-self_test
ok 8. total counts direct dirs only
ok 9. deterministic repeat
ok 10. cli report exit0 exact
ok 11. cli --check missing exit1 same report
ok 12. cli --json --check exit1 object
ok 13. cli bad arg exit2 empty stdout
ok 14. cli two roots exit2 empty stdout
ok 15. cli missing root exit2 empty stdout
ok 16. cli non-dir root exit2 empty stdout
ok 17. cli --check clean exit0
ok 18. cli --json=value exit2
all checks passed
~~~

Exit code: 0. No check failed in that run, so `inventory_self_tests.py`
was not changed (its `--json`/`--check` behaviour and exit codes
0/1/2 are unchanged) and `self_test.py`/fixtures were not changed.
The same exact output is also in ARTIFACTS.md in this folder.

## Untested

- A fresh run from this writing step: it cannot execute
  `python3 self_test.py`, so the fresh confirmation of the current
  bytes is left for the owner/host with the command above. The
  recorded run above is the runner's, at 2026-12-13 11:43 UTC.
- Running against the real repository `tools/` tree (default root):
  exercised only against synthetic fixture trees by the self-test,
  so the live inventory of the current repo is unconfirmed.
- Symlinked tool folders (followed via `is_dir(follow_symlinks=True)`
  but not fixture-tested), unreadable directories (skipped during
  scan), and case-insensitive filesystems where `SELF_TEST.PY`
  spelling may differ.
- Non-UTF-8 or unusual folder names beyond normal string sorting.
