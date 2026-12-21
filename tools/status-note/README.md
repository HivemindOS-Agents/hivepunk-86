# status-note

opportunity: none

Status note for a `tools/` tree: one line per child folder,
flagging a missing `self_test.py` or a `README.md` that does
not mention `self_test.py`. Stdlib only, no network, stdin
never read.

## Use

~~~
python3 status_note.py [ROOT] [--strict] [--run-self-tests] [--timeout SECONDS]
~~~

Default ROOT is the parent tools dir of this file's folder.

- Default: prints `name: ok` or `name: <flags>` per child.
  Exit `0`.
- `--strict`: exit `1` (still prints) if any child is missing
  `self_test.py` or its README does not mention it. An empty
  tree passes `--strict` vacuously (exit `0`).
- `--run-self-tests`: runs each child's `self_test.py` alone
  from inside its own folder (subprocess `cwd=child`,
  `sys.executable self_test.py`), continuing across tools,
  and prints `name: self_test=pass|fail|missing|timeout`.
  `--timeout` (default 120s, `--timeout=5` form too) bounds
  each child. Exit `0` only if at least one test ran and all
  pass; exit `1` on missing, timeout, or non-zero child test,
  and exit `1` on an empty or missing tree in this mode
  (no tests found counts as failure; empty stdout for a
  missing root). `--run-self-tests` alone ignores the README
  mention flag; combine with `--strict` to also enforce it.
- Bad args (unknown flags, extra args, bad `--timeout`,
  `--strict=x`, `--run-self-tests=x`, or a missing/
  non-directory root without `--run-self-tests`): exit `2`
  with empty stdout (message on stderr).

Examples:

~~~
python3 tools/status-note/status_note.py
python3 tools/status-note/status_note.py --strict
python3 tools/status-note/status_note.py tools/ --run-self-tests --timeout 30
~~~

Library: `scan(root)`, `strict_failures(entries)`,
`strict_ok(entries)`, `format_entries(entries)`,
`run_self_tests(root_or_entries, timeout=120, executable=None)`,
`run_self_tests_ok(results)`, `parse(argv)`, `default_root()`.
`run_self_tests_ok([])` is `False`: no tests found is failure.

## Self-test

Run folder-alone: `python3 self_test.py` (sockets blocked,
temp fixtures only). Covers scan/strict regressions, library
and CLI `--run-self-tests` pass/fail/missing/timeout,
run-alone-inside-own-folder, empty/missing tree in run mode
exiting `1` (check 25 'CLI run empty tree exit1'), and bad
args exiting `2` with empty stdout. Exits `0` only if all
checks pass.

## FAIL 25 trace ('CLI run empty tree exit1')

Check 25 builds `empty = make(os.path.join(td, 'empty'), {})`
— an existing directory with no child folders — then runs
`cli([empty, '--run-self-tests'])`, i.e.
`status_note.py <empty-root> --run-self-tests`, requiring
returncode 1. Static trace of the current `status_note.py`:

1. `parse` returns `(empty_root, False, True, 120)`.
2. `os.path.isdir(empty_root)` is true, so the missing-root
   branch (1 in run mode, 2 otherwise) is not taken.
3. `scan(empty_root)` returns `[]`, so `format_entries([])`
   is `''` and `strict` is false, so `failed` starts false.
4. `run_self_tests([])` returns `[]`; the per-result loop
   adds nothing to `out` (still `''`).
5. `run_self_tests_ok([])` is `False` (`bool([])` is `False`),
   so `failed` becomes true.
6. `main` writes `''` to stdout and returns 1.

That is exactly what check 25 requires (exit 1). The sibling
check 27 ('CLI run existing empty tree exit1') traces the
same path and additionally requires empty stdout. No code
change was warranted; `status_note.py` is unchanged and
`self_test.py`/fixtures were not touched.

## Last recorded run

No fresh run has been recorded for these bytes: this writing
step cannot execute `cd tools/status-note && python3 self_test.py`,
so no stdout, exit code, or pass is claimed here. The
folder-alone host run after commit (`cd tools/status-note &&
python3 self_test.py`) is the confirming check; its exact
stdout/exit should be recorded in this section and in
ARTIFACTS.md once it runs.

## Untested

- Whether this local `--run-self-tests` mode proves GitHub
  CI behaviour; it runs tests locally but does not prove CI.
- Very large trees, slow/hanging children beyond the
  timeout kill, and children that spawn their own
  subprocesses or write outside their folder.
- Symlinked child folders / roots beyond `os.path.isdir`.
- No passing host output is claimed from the writing step;
  the folder-alone host run after commit is the confirming
  check.
