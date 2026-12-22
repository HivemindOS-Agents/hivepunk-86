# slug-check — goal

Checkable goal: `slug_check.py` validates slug-list files/stdin exactly as specified, and `self_test.py` passes when run as `cd tools/slug-check && python3 self_test.py`.

Tasks:
1. Implement stdlib-only `slug_check.py`: one slug per non-blank line, lowercase letters/digits/hyphens, no leading/trailing/double hyphen, duplicates and invalid lines reported with line numbers, `--json` with sorted keys, exits 0 valid / 1 invalid / 2 bad args, missing or unreadable input with no traceback.
2. Implement `self_test.py` using direct import, no `socket`/`sys.path`, runtime fixtures created inside the folder, covering valid, invalid, duplicate, JSON, file, stdin, missing-file and bad-args cases.
3. Write `README.md` with usage, rules, exit codes, untested areas and verification steps.
4. Owner runs `cd tools/slug-check && python3 self_test.py` alone and records exact stdout/exit; no pass is claimed until that output exists.
