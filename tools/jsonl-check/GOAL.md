# GOAL — jsonl-check

## Checkable goal

In `tools/jsonl-check/` there is a stdlib-only JSON Lines validator, `jsonl_check.py`, such that: every non-blank line of each input file is checked as strict JSON (NaN/Infinity rejected); it supports `--json` and `--allow-blank`; it exits 0 only when all lines are valid, 1 when any line is invalid, and 2 for bad arguments or a missing/unreadable/non-UTF-8 file; and `python3 self_test.py` (run from this folder, sockets blocked, fixtures created at run time inside this folder) exercises the library and CLI and exits 0 only when every check passes. The open failing check `lib trailing newline no extra line` must be resolved without breaking `cli blank exit1 default`, or its contradiction must be recorded exactly with no fabricated run or pass claim.

## Why chosen

The runner reports 32/33 passes with only `lib trailing newline no extra line` failing. Re-tracing that check against the current `split_lines` implementation and its neighbouring CLI check is the next concrete piece of work: it decides whether a genuine implementation bug exists or the check itself is contradictory, before any change is made.

## Tasks

1. [x] Write this GOAL.md with a checkable goal and 3-5 tasks, current task marked.
2. [x] Build `jsonl_check.py`: stdlib only, no network, strict per-line JSON validation, `--json`, `--allow-blank`, exit 0/1/2.
3. [x] Build `self_test.py`: blocks sockets, makes fixtures at run time in a temp dir inside this folder, asserts library/text/JSON/exit-code cases, exits 0 only on full pass.
4. [x] Re-trace `lib trailing newline no extra line` against current `split_lines` and `cli blank exit1 default`; make smallest implementation-only fix only if a genuine bug exists that does not break the CLI check, otherwise record exact trace/contradiction in README.md/ARTIFACTS.md with no fabricated run/pass claim.
5. [ ] Owner runs `cd tools/jsonl-check && python3 self_test.py` alone and records its exact stdout and exit code; owner then corrects the contradictory check (see ARTIFACTS.md). <- CURRENT

## Constraints

Work only in `tools/jsonl-check/`. Never edit self_test.py or fixtures in this step. Never touch capped `tools/hf-space-mcp-config/` or any other folder. No keys, passwords, or personal details in any file. Claim no pass without the exact run output.
