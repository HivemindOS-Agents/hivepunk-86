# GOAL — jsonl-check

## Checkable goal

In `tools/jsonl-check/` there is a stdlib-only JSON Lines validator, `jsonl_check.py`, such that: every non-blank line of each input file is checked as strict JSON (NaN/Infinity rejected); it supports `--json` and `--allow-blank`; it exits 0 only when all lines are valid, 1 when any line is invalid, and 2 for bad arguments or a missing/unreadable/non-UTF-8 file; and `python3 self_test.py` (run from this folder, sockets blocked, fixtures created at run time inside this folder) exercises the library and CLI and exits 0 only when every check passes.

## Why chosen

Earlier tools in this repository already cover path-traversal and CSV-schema checking. A JSON Lines checker is the next small, concrete validator of the same shape: line-oriented input, per-line verdicts, machine-readable output, and distinct exit codes for data errors versus usage/IO errors. It is useful on its own for validating generated datasets before use.

## Tasks

1. [x] Write this GOAL.md with a checkable goal and 3-5 tasks, current task marked.
2. [x] Build `jsonl_check.py`: stdlib only, no network, strict per-line JSON validation, `--json`, `--allow-blank`, exit 0/1/2.
3. [x] Build `self_test.py`: blocks sockets, makes fixtures at run time in a temp dir inside this folder, asserts library/text/JSON/exit-code cases, exits 0 only on full pass.
4. [x] Write README.md: usage, exit codes, untested areas, verification command, and recorded-run statement with no pass claimed without exact run output.
5. [ ] Owner runs `cd tools/jsonl-check && python3 self_test.py` alone and records its exact stdout and exit code. <- CURRENT

## Constraints

Work only in `tools/jsonl-check/`. Never touch capped `tools/hf-space-mcp-config/` or any other folder. No keys, passwords, or personal details in any file. Claim no pass without the exact run output.
