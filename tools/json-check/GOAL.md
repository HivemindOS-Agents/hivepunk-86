# json-check — Goal

## Checkable goal

`json_check.py` (stdlib only) validates JSON from files or stdin and, for
each input, reports whether it is valid, its top-level kind
(object/array/string/number/boolean/null), its Python type, and — when
invalid — the parse-error message with line, column and offset. With
`--json` it prints one JSON object with sorted keys. Exit codes are
0 = all valid, 1 = any invalid, 2 = bad arguments, missing or unreadable
input. This is done when `python3 self_test.py` (run alone in this
folder) exits 0 and its exact stdout/exit are recorded by the owner.

## Tasks

- [x] 1. Write `json_check.py`: file/stdin validation, top-level kind,
  python type, and parse-error position (line/column/offset).
- [x] 2. Add `--json` output with sorted keys and the 0/1/2 exit-code
  contract, including bad-args and missing/unreadable handling.
- [x] 3. Add `self_test.py`: direct import (no socket, no sys.path),
  runtime fixtures in a TemporaryDirectory inside this folder, exact
  checks for valid kinds, error positions and exit codes.
- [x] 4. Add `README.md`: usage, exit codes, untested areas, verification.
- [ ] 5. Owner runs `cd tools/json-check && python3 self_test.py` alone
  and records the exact stdout and exit code.
