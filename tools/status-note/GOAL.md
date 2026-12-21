# Goal — status-note FAIL 25 repair

## Checkable goal

FAIL 25 'CLI run empty tree exit1' in `tools/status-note/self_test.py`
passes on a fresh folder-alone run: `python3 self_test.py` in
`tools/status-note/` prints the exact stdout for all checks
(including `ok 25. CLI run empty tree exit1` and `ok 27. CLI run
existing empty tree exit1`), exits 0, and the exact stdout/exit
are recorded in README.md and ARTIFACTS.md. Check 25 itself is:
build an existing empty root, run
`status_note.py <empty-root> --run-self-tests`, and require
returncode 1.

## Why this was chosen

An empty tools tree is the boundary case for `--run-self-tests`:
no tests found must count as failure (exit 1), not as a vacuous
pass. If that regressed, a tree with no self-tests at all would
report success. Check 25 pins that boundary in the CLI; check 27
pins the same for a second existing empty tree.

## Tasks

1. [x] Trace check 25 through the current `status_note.py`:
   parse, empty-root check, `scan`, `run_self_tests`,
   `run_self_tests_ok`, stdout and return value.
2. [x] Make the smallest fix to the tool implementation only
   (never `self_test.py`/fixtures) if the trace shows a defect.
   Trace shows no defect, so no change was made.
3. [x] Record the trace, verification command, and exit-code
   notes in README.md and ARTIFACTS.md in this folder.
4. [ ] (current) Owner reruns `cd tools/status-note && python3 self_test.py`
   alone and records exact stdout/exit in README.md/ARTIFACTS.md.
5. [ ] If the fresh run still shows FAIL 25, apply the smallest
   implementation fix, rerun alone, and update the recorded
   output; claim a pass only with that exact output.
