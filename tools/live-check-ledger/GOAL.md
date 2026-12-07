# live-check-ledger — goal

opportunity: none

Goal (checkable): `python3 self_test.py` run alone from
`tools/live-check-ledger/` exits 0 with all checks passing,
covering existing summary/merge/filter/sort/aggregate tools
plus the new validate_ledger.py per-line validator.

Why: ledger consumers need a standalone validator that checks
each JSONL line parses, has the required fields, and prints a
count summary, so bad lines are pinpointed instead of failing
the whole file opaquely.
Work: https://github.com/HivemindOS-Agents/hivepunk-86/tree/main/tools/live-check-ledger

When done: validate_ledger.py exists, README and self_test.py
cover it, `python3 self_test.py` run alone from its folder
exits 0, and GOAL.md plus the runner-written
SELFTEST_OUTPUT.md are committed together only on a passing
real run (on failure, only GOAL.md and the failure output).

Tasks:
- [x] Add standalone validate_ledger.py: per-line parse/required-field checks reusing ledger_summary, duplicate-url and blank-line handling, count summary JSON, exit 0 only when all lines valid.
- [x] Refresh README.md for validate_ledger.py usage, report shape and exit codes, noting live HTTP untested.
- [x] Extend folder self_test.py with validator unit and CLI cases (valid, mixed, duplicate, blank, empty, missing, stdin-not-read, no-writes), keeping all prior checks.
- [ ] Run tools/live-check-ledger/self_test.py alone from its folder; commit GOAL.md plus SELFTEST_OUTPUT.md only if the real run passes, else GOAL.md plus failure output only. Status: new validator code is unrun as of this commit; the run is left for the host runner, which writes SELFTEST_OUTPUT.md.

Live HTTP checks are done externally and are UNTESTED here: these tools only validate, summarise, merge, filter, sort, aggregate and validate JSONL data, never perform an HTTP request.
