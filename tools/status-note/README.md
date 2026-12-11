# status-note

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
