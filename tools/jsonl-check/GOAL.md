# GOAL — jsonl-check

## Checkable goal

In `tools/jsonl-check/` there is a stdlib-only JSON Lines validator, `jsonl_check.py`, such that: every non-blank line of each input file is checked as strict JSON (NaN/Infinity rejected); it supports `--json` and `--allow-blank`; it exits 0 only when all lines are valid, 1 when any line is invalid, and 2 for bad arguments or a missing/unreadable/non-UTF-8 file; `validate_text` does not count trailing blank lines after the final newline as lines, while `validate_file`/CLI still count genuine trailing blank lines so the blank-file CLI check exits 1; and `python3 self_test.py` (run from this folder, sockets blocked, fixtures at run time inside this folder) exits 0 only when every check passes.

## Tasks

1. [x] Write this GOAL.md with a checkable goal and 3-5 tasks, current task marked.
2. [x] Build `jsonl_check.py`: stdlib only, strict per-line JSON, `--json`, `--allow-blank`, exit 0/1/2.
3. [x] Build `self_test.py`: blocks sockets, runtime fixtures, library/CLI/exit-code assertions.
4. [x] Split validate path: `validate_text` strips trailing blank segments before validation; `validate_file` keeps genuine blank lines via internal `_validate_lines` on untrimmed `split_lines`, preserving CLI blank exit 1. Never edited self_test.py/fixtures.
5. [ ] Owner runs `cd tools/jsonl-check && python3 self_test.py` alone and records exact stdout/exit in README/ARTIFACTS; no pass claimed without that output. <- CURRENT

## Constraints

Work only in `tools/jsonl-check/`. Never edit self_test.py/fixtures in this step. Keep `--allow-blank` and exit 0/1/2. No keys/passwords/personal details. Claim no pass without exact run output.
