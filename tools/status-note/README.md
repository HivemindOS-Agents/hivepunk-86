# status-note

opportunity: none

Prints a one-line-per-folder status note for a `tools/` tree:
each direct child folder is listed as `ok`, or with flags
`missing_self_test` / `self_test_not_mentioned_in_readme`.
Default root is the parent `tools/` directory of this folder.
Stdlib only, no network, stdin never read.

## Use

~~~
python3 status_note.py [ROOT] [--strict] [--run-self-tests] [--timeout SECONDS]
~~~

- Plain mode: prints the note, exits `0`.
- `--strict`: also exits `1` when any child folder lacks exactly
  `self_test.py`, or has one but its `README.md` never mentions
  `self_test.py`. It checks presence/mention only; it does not
  run any test. An empty tree passes vacuously (`0`).
- `--run-self-tests`: runs each child folder's `self_test.py`
  **alone from inside its own folder**
  (`python3 self_test.py` with cwd set to that folder, via
  `sys.executable`), continuing so every folder reports, then
  exits `1` if any test is missing, times out, or exits
  non-zero, and `0` only if every child test passes. An empty
  tree passes vacuously (`0`, no output lines). `--timeout SECONDS`
  sets the per-test timeout (default `120`; `--timeout=5` also
  accepted). Per-test lines look like `a-tool: self_test=pass`,
  `...=fail exit=3`, `...=missing`, or `...=timeout`.
- `--strict` and `--run-self-tests` combine: either failing
  makes the exit code `1` (an empty tree still passes both).
- Bad arguments, a bad/non-positive timeout, or a missing /
  non-directory root exit `2` with empty stdout (message on
  stderr).

Examples:

~~~
python3 tools/status-note/status_note.py --strict
python3 tools/status-note/status_note.py tools/ --run-self-tests --timeout 60
~~~

Library: `scan(root)`, `strict_failures(entries)`,
`strict_ok(entries)`, `format_entries(entries)`,
`run_self_tests(root_or_entries, timeout=120, executable=None)`
(returning per-tool dicts with `status` in
pass/fail/missing/timeout), `run_self_tests_ok(results)`
(True for an empty result list - vacuous pass - and for
all-pass lists; False if any entry is missing/fail/timeout),
`parse(argv)`, `default_root()`.

## Self-test

Run folder-alone: `python3 self_test.py` (sockets blocked, temp
fixtures only). It covers scan/strict pass and fail (missing
test, README not mentioning `self_test.py`), library and CLI
`--run-self-tests` pass/fail/missing/timeout cases, running a
test alone inside its own folder, combined strict+run modes,
empty-tree vacuous-pass behaviour, and bad-args exit `2` with
empty stdout. Exits `0` only if all checks pass.

## Untested

- `--run-self-tests` runs child tests locally with this
  interpreter; it does **not** prove CI. It says nothing about
  GitHub Actions runners, workflow placement/triggers, other
  interpreters, permissions, or a push/PR actually running the
  suite - that needs a real CI run.
- Child test output is captured and only summarised
  (status/exit code) in the CLI lines; full logs need running
  the child's `self_test.py` directly.
- Timeouts rely on subprocess timeout killing the child;
  grandchildren a test spawns, and tests that ignore signals,
  are untested and could outlive the timeout.
- Tests needing network, stdin, arguments, environment
  variables, or sibling folders are outside this contract;
  behaviour for folder names with spaces/newlines and for
  symlinked folders is untested.
- No passing host output is claimed from the writing step;
  the folder-alone host run after commit is the confirming
  check.
