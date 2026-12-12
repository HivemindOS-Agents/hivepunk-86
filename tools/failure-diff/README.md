# failure-diff

opportunity: opp-86-217

Surface failing self-test output for a `tools/` tree, mirroring
the `--diff` idea for status-json / workflow-sync-check, as a
standalone tool (the status-json folder is closed for its own
work). Stdlib only, no network, stdin never read.

## Use

~~~
python3 failure_diff.py [ROOT] [--run-self-tests] [--diff] [--json] [--quiet] [--timeout SECONDS] [--max-lines N]
~~~

Default ROOT is the parent `tools/` dir of this file's folder.

- Plain scan (default): one `<name>: ok|missing_self_test`
  line per child folder. Exit `0` (informational).
- `--run-self-tests`: runs each child's `self_test.py` alone
  inside its folder (default timeout 120s, `--timeout=SECONDS`
  too) and adds `<name>: self_test=pass|fail|missing|timeout
  [ exit=N]` lines. Exit `0` only if at least one test ran
  and all pass; exit `1` otherwise (including empty tree).
- `--diff`: with `--run-self-tests`, also prints the failing
  children's output, one `FAIL <name>: <line>` per
  stdout/stderr line, plus a synthesised line for
  missing/timeout children with no output. Passing output
  is never shown. Without `--diff`, child stdout/stderr is
  never shown. Without `--run-self-tests`, `--diff` has no
  effect on output.
- `--max-lines N`: caps failing-output lines printed (plain
  and `--quiet`) and stored in JSON `output_lines`, per
  failing tool, at N real lines. Default is no cap (all
  lines). When a tool exceeds N, one extra marker line
  `FAIL <name>: ... truncated (K more lines)` follows the N
  shown lines (K = lines omitted), so a capped tool shows
  N+1 lines total in that mode. Applies only where failing
  lines are shown (`--diff` with `--run-self-tests`); it does
  not affect scan/result summary lines. `--max-lines=N` form
  also accepted. N must be a positive integer.
- `--json`: one JSON object (`root, ok, exit_code,
  run_self_tests, diff, quiet, max_lines, tools, summary`;
  `max_lines` is the cap or `null` when uncapped). With
  `--diff --run-self-tests`, each tool gets `output_lines`:
  the `FAIL ...` lines for failing tools (capped+marker when
  `--max-lines` applies), `[]` for passing.
  Exit codes unchanged.
- `--quiet`: silent on success (exit `0`) in plain and JSON
  modes. On failure: plain+`--diff` shows *only* failing
  lines (capped when `--max-lines` given); plain without
  `--diff` shows normal lines; `--json` still emits the
  parseable JSON object (quiet never suppresses failure JSON).
- Exit `1` on run failure or (run mode) missing root; exit
  `2` on bad arguments (including `--diff=x`, `--json=x`,
  bad `--timeout`, bad/non-positive `--max-lines`, extra
  args) or (scan mode) missing root.
  Bad args / missing root always have empty stdout.

Examples:

~~~
python3 tools/failure-diff/failure_diff.py --run-self-tests --diff
python3 tools/failure-diff/failure_diff.py tools/ --run-self-tests --diff --json --max-lines 20
python3 tools/failure-diff/failure_diff.py tools/ --run-self-tests --diff --quiet --timeout 60 --max-lines=50
~~~

Library: `scan(root)`, `run_self_tests(entries, timeout)`,
`failing_lines(result, max_lines=None)`, `parse(argv)`
(returns `..., quiet, max_lines`), `main(argv)`.

## Self-test

Run folder-alone: `python3 self_test.py` (sockets blocked,
temp fixtures only). Covers parse/bad-args, `failing_lines`,
run pass/fail/missing/timeout, the regression that `--diff`
shows a failing fixture's stdout+stderr while no `--diff`
hides it and passing output is never shown, `--json`
per-tool `output_lines`, `--quiet` (silent success; only
failing lines on plain failure; JSON still emitted), and
exits `0`/`1`/`2` with empty stdout on bad args/missing roots.
Also covers `--max-lines`: unit cap/marker (incl. singular
"1 more line"), cap equal/over line count (no marker),
default uncapped, plain cap, JSON embedding with
`max_lines` field, `--quiet+--diff` cap, `--quiet+--json+--diff`
cap, and bad values (`0`, negative, non-integer, float,
empty, missing) at parser and CLI level.
Exits `0` only if all checks pass.

## Untested

- Real `tools/` tree beyond temp fixtures; default root is
  checked as a path only indirectly.
- Timeout beyond a 1s timeout vs a 5s-sleep fixture;
  signals, concurrency, children spawning subprocesses.
- Children writing very large output with no cap (all lines
  are kept; use `--max-lines` to bound display), non-UTF-8
  child output, and symlinked folders.
- stderr on quiet success/failure is not asserted.
- No passing host output is claimed from the writing step;
  the folder-alone host run after commit is the confirming
  check.
