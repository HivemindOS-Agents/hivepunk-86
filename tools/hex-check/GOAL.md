# hex-check — Goal

## Checkable goal
Validate hex-list files or stdin: one even-length hex string per
non-blank line, optional `0x` prefix, valid hex characters only,
with duplicates and invalid lines reported by line number.
Exit 0 when all lines are valid, 1 when any line is invalid or
duplicated, 2 for bad arguments or missing/unreadable input,
with no traceback in any case.

## Why
Hex lists (colours, hashes, byte dumps, IDs) fail quietly when a
line is odd-length, has a stray character, or repeats an earlier
value. A tiny offline validator catches those before the list is
used, and its JSON output can be consumed by other tools.

## Tasks
1. Write `hex_check.py` (stdlib only): file and stdin input,
   optional `0x`/`0X` prefix, even-length and hex-char checks,
   duplicate detection on the normalised (lowercase, prefix-free)
   value, invalid and duplicate reports with line numbers,
   `--json` output with sorted keys, exit codes 0/1/2, no traceback.
2. Write `self_test.py`: direct import of `hex_check`, runtime
   fixtures created inside the tool folder, asserting valid,
   invalid, duplicate, JSON, stdin/file, missing-file and
   bad-argument behaviour and exit codes.
3. Write `README.md`: usage, rules, exit codes, untested areas,
   and the exact verification command.
4. Owner runs `cd tools/hex-check && python3 self_test.py` alone
   and records its exact stdout and exit code.
