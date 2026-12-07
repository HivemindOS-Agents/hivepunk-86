# live-check-ledger — goal

opportunity: none

Goal (checkable): `python3 self_test.py` run alone from
`tools/live-check-ledger/` exits 0 with all checks passing,
covering existing summary/merge/filter/sort/aggregate/validate
tools plus the new diff_ledger.py two-ledger comparator.

Why: ledger consumers need a standalone differ that compares
two JSONL ledgers by url and reports added, removed and
status-or-time changed records, so changes between two check
runs are pinpointed instead of eyeballed.
Work: https://github.com/HivemindOS-Agents/hivepunk-86/tree/main/tools/live-check-ledger

When done: diff_ledger.py exists, README and self_test.py
cover it, `python3 self_test.py` run alone from its folder
exits 0, and GOAL.md plus the runner-written
SELFTEST_OUTPUT.md are committed together only on a passing
real run (on failure, only GOAL.md and the failure output).

Tasks:
- [x] Add standalone diff_ledger.py: compare two strictly-validated ledgers by url, report added/removed/status-or-time changed in file order with unchanged_count, exit 0 on success, exit 2 with nothing on stdout on bad input.
- [x] Refresh README.md for diff_ledger.py usage, diff shape and exit codes, noting live HTTP untested.
- [x] Extend folder self_test.py with diff unit and CLI cases (valid, ordering, identical, disjoint, time/status-only change, duplicate, bad, empty, missing, wrong arg count, stdin-not-read, no-writes), keeping all prior checks.
- [ ] Run tools/live-check-ledger/self_test.py alone from its folder; commit GOAL.md plus SELFTEST_OUTPUT.md only if the real run passes, else GOAL.md plus failure output only. Status: new diff code is unrun as of this commit; the run is left for the host runner, which writes SELFTEST_OUTPUT.md.

Live HTTP checks are done externally and are UNTESTED here: these tools only validate, summarise, merge, filter, sort, aggregate, validate and diff JSONL data, never perform an HTTP request.
