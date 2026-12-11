# status-json

opportunity: none

Status for a `tools/` tree: per-tool presence/strict status and,
optionally, each tool's `self_test.py` run alone in its folder.
Stdlib only, no network, stdin never read.

Note: `tools/status-note/` and `tools/workflow-sync-check/` are
closed for their own work per progress; this step changed only
this folder, fixing the `--quiet --json` mixed-scan regression.

## Use

~~~
python3 status_json.py [ROOT] [--strict] [--run-self-tests] [--json] [--quiet] [--timeout SECONDS]
~~~

Default ROOT is the parent `tools/` dir of this file's folder.

- Plain mode: one line per child folder, `<name>: ok` or its
  flags (`missing_self_test`,
  `self_test_not_mentioned_in_readme`). Exit `0` — a plain scan
  is informational: even if some statuses are `missing`/`fail`,
  `ok` is true and exit is 0 unless `--strict` or
  `--run-self-tests` makes it a failure.
- `--strict`: exit `1` if any child lacks `self_test.py` or its
  README does not mention `self_test.py`; an empty tree passes
  (exit `0`).
- `--run-self-tests`: also runs each child's `self_test.py`
  alone inside its folder (default timeout 120s, override with
  `--timeout SECONDS` / `--timeout=SECONDS`) and adds
  `<name>: self_test=pass|fail|missing|timeout[ exit=N]` lines.
  Exit `1` unless at least one test ran and all pass — an empty
  or missing tree counts as failure (exit `1`).
- `--json`: stdout becomes one JSON object instead of the plain
  lines, exit codes unchanged:

~~~json
{"root": "...", "ok": true, "exit_code": 0, "strict": false,
 "run_self_tests": true, "quiet": false,
 "tools": [{"name": "alpha", "path": "...", "status": "pass",
   "has_self_test": true, "readme_mentions_self_test": true,
   "flags": [], "returncode": 0}],
 "summary": {"total": 1, "pass": 1, "fail": 0, "failing": 0,
   "missing": 0, "timeout": 0, "strict_ok": true,
   "run_ok": true, "ok": true}}
~~~

  Per-tool `status`: in run mode `pass`/`fail`/`missing`/
  `timeout` from actually running the test; in scan/strict
  mode `pass` (present and mentioned in README), `fail`
  (present but not mentioned), or `missing` (no
  `self_test.py`). `returncode` is the child's exit code, or
  `null` for missing/timeout/scan mode. `summary.failing`
  counts fail+timeout+missing in run mode (fail+missing
  otherwise); `summary.run_ok` is `null` when not running tests.
- `--quiet`: stdout is empty on success (exit `0`) in both plain
  and `--json` modes, for plain, `--strict`, and
  `--run-self-tests` runs. Failures still emit their normal
  output: plain lines or the JSON object (with `"quiet": true`),
  exit `1`, including an empty-tree `--run-self-tests` JSON run.
  In particular `--quiet --json --strict` (or `--run-self-tests`)
  on a mixed tree exits `1` and still emits a parseable JSON
  object — quiet never suppresses failure output. A plain
  `--quiet --json` scan (no `--strict`/`--run-self-tests`) of a
  mixed tree is exit `0`/`ok=true`, so it is silent like any
  other success. A missing root with `--run-self-tests` plus
  `--quiet` still exits `1` with empty stdout (no root to
  report), as before.
- Exit `2` on bad arguments (including `--json=x`,
  `--strict=x`, `--run-self-tests=x`, `--quiet=x`, bad
  `--timeout`, extra positional args) or, without
  `--run-self-tests`, a missing/non-directory ROOT — stdout is
  empty in all these cases, even with `--json`/`--quiet`
  (the error goes to stderr).

Examples:

~~~
python3 tools/status-json/status_json.py
python3 tools/status-json/status_json.py --strict --json
python3 tools/status-json/status_json.py --run-self-tests --json --timeout 60
python3 tools/status-json/status_json.py tools/ --json --quiet
python3 tools/status-json/status_json.py tools/ --json --quiet --strict
~~~

Library: `scan(root)`, `strict_failures(entries)`,
`strict_ok(entries)`, `format_entries(entries)`,
`run_self_tests(root_or_entries, timeout, executable)`,
`run_self_tests_ok(results)`,
`summarise(entries, results, strict, run)`,
`parse(argv) -> (root_or_None, strict, run, as_json, timeout, quiet)`,
`main(argv)`.

## Self-test

Run folder-alone: `python3 self_test.py` (sockets blocked,
temp fixtures only). Covers library scan/strict/parse,
plain-mode regressions, `--json` parsing for plain/strict/
empty/mixed trees, `--run-self-tests --json` per-tool
pass/fail/missing/timeout statuses, summaries and
`exit_code`, `--quiet` silent success (plain/JSON/strict/run)
and noisy failure (plain/JSON/strict/run/empty-run, including
`quiet json scan/strict mixed exit1 parse` and the plain-scan
mixed exit-0-silent counterpart), exit codes `0`/`1`/`2`, and
empty stdout on bad args (including `--quiet=x`) and missing
roots even with `--json`/`--quiet`.
Exits `0` only if all checks pass.

## Untested

- Real `tools/` scan in this repository beyond the temp
  fixtures; the default-root value is checked as a path only.
- Slow-child timeout handling beyond a 1s timeout against a
  5s sleep fixture; signals/concurrency beyond one timeout
  are untested. JSON `stdout`/`stderr` of child tests are not
  included in `--json` output (only in the library
  `run_self_tests` results).
- Symlinked child folders, unreadable READMEs beyond the
  `OSError -> not mentioned` fallback, and non-UTF-8 README
  content (read with replacement) are untested.
- `--quiet` on a successful run is checked via temp fixtures;
  stderr on quiet success/failure is not asserted.
- No passing host output is claimed from the writing step;
  the folder-alone host run after commit is the confirming
  check.
