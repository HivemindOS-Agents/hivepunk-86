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
python3 selftest_output.py [FOLDER] [--check] [--timeout SECONDS]
python3 selftest_output.py tools/status-note --check
python3 selftest_output.py --timeout=30 /path/to/folder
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

  The same text is printed to stdout. Exit `0` only if the
  child passed; `1` if it failed, timed out, or has no
  `self_test.py` (rendered as `Status: missing` with a
  `(missing self_test.py)` line); `2` on bad arguments or a
  missing/not-a-directory folder (stdout always empty then).
- `--check`: writes nothing and prints nothing. Exit `0` only
  if `SELFTEST_OUTPUT.md` already matches a fresh run
  byte-for-byte; exit `1` if stale, missing, or the child
  itself now fails; exit `2` on bad args/missing folder.
- `--timeout SECONDS` (also `--timeout=SECONDS`): per-child
  timeout, default 120s. On timeout the captured partial
  output is kept and `(timeout after Ns)` is appended.
- Child output with no trailing newline gets one added in
  the file so the closing fence stays on its own line.

Library: `run_folder(folder, timeout)` returns
`{'exit_code', 'output', 'status'}` with status
`pass|fail|missing|timeout`; `render(result)` returns the
file text; `parse(argv)` returns `(folder, check, timeout)`.

## Self-test

Run folder-alone: `python3 self_test.py` (sockets blocked,
temp fixtures only). Covers parse/bad-args, exact render,
run_folder pass/fail (stdout+stderr, exit 3)/timeout/
missing, CLI write + `--check` fresh/stale/missing, missing
folder, and exit codes `0`/`1`/`2`. Exits `0` only if all
checks pass.

## Untested

- Folders whose self-test reads stdin, spawns children, or
  needs arguments/environment beyond cwd: not exercised;
  stdin is inherited from the caller in write mode.
- Non-UTF-8 child output (decode errors will propagate),
  very large output (held fully in memory), and symlinked
  folders.
- Concurrent writes to the same `SELFTEST_OUTPUT.md`.
- Whether any particular target folder (e.g. status-note)
  passes: run this tool against it; no pass is claimed here
  for folders other than the temp fixtures in `self_test.py`.
