# hex-check

opportunity: none

Offline, stdlib-only validator for hex-list files or stdin.

## Rules
- One hex string per non-blank line; blank lines are skipped.
- Optional `0x` or `0X` prefix.
- After the prefix the value must be non-empty, even-length, and
  contain only hex characters (`0-9`, `a-f`, `A-F`); no internal
  whitespace.
- Duplicates are detected on the normalised value (lowercase,
  prefix removed), so `0xAB` and `ab` are duplicates.
- Invalid and duplicate lines are reported with file and line
  numbers, and a reason for invalid lines.

## Usage
```
python3 hex_check.py list.txt
python3 hex_check.py a.txt b.txt
python3 hex_check.py --json list.txt
cat list.txt | python3 hex_check.py
cat list.txt | python3 hex_check.py --json
```

Human output lists each entry as ok/invalid/duplicate plus a
summary line. `--json` prints one object with sorted keys:
`valid`, `valid_count`, `total_nonblank`, `entries`,
`duplicates`, `invalid`.

## Exit codes
- `0` — every non-blank line is valid and there are no duplicates.
- `1` — at least one invalid or duplicate line.
- `2` — bad arguments, or a missing/unreadable input file.
  Errors are printed without a traceback.

## Self-test
```
cd tools/hex-check && python3 self_test.py
```
It imports `hex_check` directly, creates fixtures in a
`TemporaryDirectory` inside this folder, and checks valid,
invalid, duplicate, JSON, file, missing-file and bad-argument
behaviour. Its exact stdout/exit are recorded by the owner run;
no pass is claimed here without that run.

## Untested
- The real stdin path (`cat list.txt | python3 hex_check.py`) is
  not exercised by the self-test, which calls `validate_lines`
  and file inputs directly.
- Non-UTF-8 input, very large files, and files with CRLF line
  endings are not covered by fixtures.
- Behaviour when a file and stdin are mixed is out of scope:
  with no file arguments all input comes from stdin.
