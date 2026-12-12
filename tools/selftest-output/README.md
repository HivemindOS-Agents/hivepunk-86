# selftest-output

opportunity: none

Run another folder's `self_test.py` alone (inside that folder)
and record its exact output in that folder's
`SELFTEST_OUTPUT.md`, or verify a committed
`SELFTEST_OUTPUT.md` still matches a fresh run. This proves a
tool works when its folder is checked out alone, not only
when files elsewhere in a repo are reachable. Stdlib only,
no network, stdin never read.

## Use

~~~
python3 selftest_output.py [FOLDER] [--check] [--json] [--timeout SECONDS]
python3 selftest_output.py tools/status-note --check
python3 selftest_output.py --json --timeout=30 /path/to/folder
python3 selftest_output.py --json --check tools/status-note
~~~

Default `FOLDER` is this file's folder.

- Write mode (default): runs `python3 self_test.py` with cwd
  set to `FOLDER`, captures stdout+stderr verbatim, writes
  `FOLDER/SELFTEST_OUTPUT.md`:

~~~
# SELFTEST_OUTPUT

Command (run alone in this folder): `python3 self_test.py`
Exit: 0
Status: pass

<exact child stdout+stderr>
~~~

  The same text is printed to stdout (unless `--json`).
  Exit `0` only if the child passed; `1` if it failed, timed
  out, or has no `self_test.py` (rendered as
  `Status: missing` with a `(missing self_test.py)` line);
  `2` on bad arguments or a missing/not-a-directory folder
  (stdout always empty then).
- `--check`: writes nothing and (unless `--json`) prints
  nothing. Exit `0` only if `SELFTEST_OUTPUT.md` already
  matches a fresh run byte-for-byte; exit `1` if stale or
  missing; exit `2` on bad args/missing folder. Note a fresh
  file for a failing child still matches, so `--check` can
  exit `0` while `status` in JSON is `fail`/`missing`.
- `--json`: prints exactly one JSON object on one line to
  stdout instead of the rendered text / silence, with exit
  codes unchanged. Keys (sorted): `folder` (target folder),
  `exit_code` (this process's exit code), `passed`
  (`exit_code == 0`), `output_file` (path of
  `FOLDER/SELFTEST_OUTPUT.md`), `child_exit_code` (child's
  `self_test.py` exit; 1 for missing/timeout), `status`
  (`pass|fail|missing|timeout`), `check` (bool),
  `written` (bool; always false with `--check`). Example:

~~~
{"check": false, "child_exit_code": 0, "exit_code": 0, "folder": "/path/to/folder", "output_file": "/path/to/folder/SELFTEST_OUTPUT.md", "passed": true, "status": "pass", "written": true}
~~~

  Bad args / missing folder still exit `2` with empty stdout
  (no JSON object); the error goes to stderr. `--json=<v>`
  is a bad argument.
- `--timeout SECONDS` (also `--timeout=SECONDS`): per-child
  timeout, default 120s. On timeout the captured partial
  output is kept and `(timeout after Ns)` is appended.
- Child output with no trailing newline gets one added in
  the file so the closing fence stays on its own line.

Library: `run_folder(folder, timeout)` returns
`{'exit_code', 'output', 'status'}` with status
`pass|fail|missing|timeout`; `render(result)` returns the
file text; `parse(argv)` returns
`(folder, check, timeout, as_json)`.

## Self-test

Run folder-alone: `python3 self_test.py` (sockets blocked,
temp fixtures only). Covers parse/bad-args (incl.
`--json=x`), exact render, run_folder pass/fail
(stdout+stderr, exit 3)/timeout/missing, CLI write +
`--check` fresh/stale/missing, missing folder, exit codes
`0`/`1`/`2`, and `--json` on pass (write+check), fail,
missing self_test, timeout, stale/missing `--check` output,
and missing-folder/bad-arg errors (exit 2, empty stdout).
Exits `0` only if all checks pass. Its printed output is
deterministic: the temp-directory prefix is normalised to
`<tmp>` in check names, so this folder's own
`SELFTEST_OUTPUT.md` (written by this tool) can pass a fresh
`--check` instead of differing every run by temp suffix.

## Untested

- `--json` on the default folder (no FOLDER argument) and
  with relative folder paths: field values follow the given
  path; only absolute temp-folder paths are asserted.
- Folders whose self-test reads stdin, spawns children, or
  needs arguments/environment beyond cwd: not exercised;
  stdin is inherited from the caller in write mode.
- Non-UTF-8 child output (decode errors will propagate),
  very large output (held fully in memory), and symlinked
  folders. Child self-tests that print their own absolute
  temp paths will likewise be run-nondeterministic; only
  this folder's self_test normalises its temp prefix.
- Concurrent writes to the same `SELFTEST_OUTPUT.md`.
- Whether any particular target folder (e.g. status-note)
  passes: run this tool against it; no pass is claimed here
  for folders other than the temp fixtures in `self_test.py`.
- No passing host output is claimed from the writing step;
  the folder-alone host run after commit is the confirming
  check (`python3 self_test.py` in this folder), after which
  `python3 selftest_output.py` / `--check` can be run here.
