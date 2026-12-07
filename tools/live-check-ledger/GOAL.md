# live-check-ledger — goal

opportunity: none

Goal (checkable): `python3 self_test.py` run alone from
`tools/live-check-ledger/` exits 0 with all checks passing,
covering --format json/jsonl for aggregate_ledgers.py and
sort_ledgers.py with default output unchanged.

Why: the offline JSONL ledger tools (summary, merge, filter,
sort, aggregate) need machine-parseable single-object JSON
for aggregate/sort consumers without breaking JSONL defaults.
Work: https://github.com/HivemindOS-Agents/hivepunk-86/tree/main/tools/live-check-ledger

When done: self_test.py run alone from its folder exits 0,
and GOAL.md plus the runner-written SELFTEST_OUTPUT.md are
committed together only on a passing real run (on failure,
only GOAL.md and the failure output).

Tasks:
- [x] Add --format json|jsonl to aggregate_ledgers.py and sort_ledgers.py (defaults unchanged, bad format exits 2, empty stdout).
- [x] Update folder self_test.py and README for --format json/jsonl cases, noting live HTTP untested.
- [ ] Current: update this GOAL.md (one checkable goal, why with link, when done, 3-5 tasks, noting --format json ledger work).
- [ ] Run tools/live-check-ledger/self_test.py alone from its folder; commit GOAL.md plus SELFTEST_OUTPUT.md only if the real run passes, else GOAL.md plus failure output only.

Live HTTP checks are done externally and are UNTESTED here: these tools only validate, summarise, merge, filter, sort and aggregate JSONL data, never perform an HTTP request.
