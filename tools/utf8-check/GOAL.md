# utf8-check — Goal

## Checkable goal

`utf8_check.py` validates UTF-8 in files and stdin text using only the Python standard library, reports byte length, valid/invalid status, each invalid sequence's byte offset and reason, and a replacement-safe preview; it supports `--json` with sorted keys and exits 0 (all valid), 1 (any invalid), 2 (bad args, missing, or unreadable input).

## Tasks

- [x] Add GOAL.md with this checkable goal and 3–5 tasks.
- [x] Implement `utf8_check.py` with `validate_bytes`, `validate_file`, `main`, file and stdin (`-`/`--stdin`, or no files) support, `--json` sorted keys, and exit codes 0/1/2.
- [x] Add `self_test.py` importing `utf8_check` directly (no socket, no sys.path), creating runtime fixtures in a temporary directory inside this folder, covering valid/invalid/truncated/empty input, file and stdin paths, JSON sorted keys, and exit codes 0/1/2.
- [x] Add README.md with usage, exit codes, untested areas, and the verification command.
- [ ] Owner verification: run `cd tools/utf8-check && python3 self_test.py` alone and record its exact stdout and exit code; do not claim a pass without that output.
