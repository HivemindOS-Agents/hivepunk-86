# GOAL — space-id-normalize repair (FAIL 60)

## Checkable goal

Make `cd tools/space-id-normalize && python3 self_test.py`, run
alone as the runner does, exit 0 with every check `ok`, in
particular check 60 `CLI components exact exit0`:
`space_id_normalize.py Hello World A__B..C --` must print exactly
`hello-world` and `a-b-c` (one per line), exit 0, empty stderr.
This step is done only when that exact stdout/exit are recorded
in README.md and ARTIFACTS.md in this folder from an actual run.

## Why chosen

FAIL 60 is the first failing check reported for this tool, so it
is the earliest point where actual behaviour diverges from the
self-test's exact expectation and must be traced before any
later check can be trusted. The check exercises the interaction
of two documented rules: component normalization and the
standalone `--` end-of-options separator.

## Tasks

1. [x] Trace FAIL 60 against the current implementation: count
   checks to locate it (first CLI check, after 59 library
   checks), and trace `parse()`/`main()` for
   `['Hello World', 'A__B..C', '--']`.
2. [x] Decide the smallest implementation-only fix (never
   self_test.py/fixtures): current `parse()` already treats a
   standalone `--` as the separator wherever it appears, so
   values are `['Hello World','A__B..C']`, output is exactly
   `hello-world\na-b-c\n`, exit 0, empty stderr — no code
   change warranted from static tracing.
3. [ ] [CURRENT] Rerun `cd tools/space-id-normalize && python3
   self_test.py` alone and record exact stdout/exit — left for
   owner, as this writing step cannot execute it; no pass is
   claimed without that run output.
4. [ ] If FAIL 60 (or any later check) still fails in that run,
   make the smallest fix to `space_id_normalize.py` only,
   rerun alone, and update the recorded output.
5. [ ] Confirm the README verification section matches the
   recorded run (command, recorded-output heading, exit-code
   notes 0/1/2) — see ARTIFACTS.md.
