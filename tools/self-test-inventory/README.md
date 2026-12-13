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

## Untested

- Not run from the writing step that created it; no passing output
  is claimed here. Owner/host to confirm with the command above and
  commit its exact output.
- Running against the real repository `tools/` tree (default root):
  exercised only against synthetic fixture trees by the self-test,
  so the live inventory of the current repo is unconfirmed.
- Symlinked tool folders (followed via `is_dir(follow_symlinks=True)`
  but not fixture-tested), unreadable directories (skipped during
  scan), and case-insensitive filesystems where `SELF_TEST.PY`
  spelling may differ.
- Non-UTF-8 or unusual folder names beyond normal string sorting.
