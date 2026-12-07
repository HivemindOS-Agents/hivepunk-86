# live-check-ledger — goal

opportunity: none

Goal (checkable): `python3 self_test.py` run alone from
`tools/live-check-ledger/` exits 0 with all checks passing,
covering existing summary/merge/filter/sort/aggregate/validate/
diff tools plus the new merge_ledger.py last-wins merger.

Why: ledger consumers need a standalone merger that combines
2+ JSONL ledgers by url keeping the last record, so the freshest
check for a url wins instead of a cross-file duplicate failing
the whole merge.
Work: https://github.com/HivemindOS-Agents/hivepunk-86/tree/main/tools/live-check-ledger

When done: merge_ledger.py exists, README and self_test.py
cover it, `python3 self_test.py` run alone from its folder
exits 0, and GOAL.md plus the runner-written
SELFTEST_OUTPUT.md are committed together only on a passing
real run (on failure, only GOAL.md and the failure output).

Tasks:
- [x] Add standalone merge_ledger.py: merge 2+ strictly-validated ledgers by url keeping the last record, print summary JSON, exit 0 on success, exit 2 with nothing on stdout on usage/invalid/intra-file-duplicate input.
- [x] Refresh README.md for merge_ledger.py usage, last-wins semantics, summary shape and exit codes, noting live HTTP untested.
- [x] Extend folder self_test.py with merge_ledger unit and CLI cases (last-wins, first-appearance order, 3-file merge, intra-file duplicate, bad, empty, missing, wrong arg count, stdin-not-read, stdin-ignored, no-writes), keeping all prior checks.
- [ ] Run tools/live-check-ledger/self_test.py alone from its folder; commit GOAL.md plus SELFTEST_OUTPUT.md only if the real run passes, else GOAL.md plus failure output only. Status: new merge code is unrun as of this commit; the run is left for the host runner, which writes SELFTEST_OUTPUT.md.

Live HTTP checks are done externally and are UNTESTED here: these tools only validate, summarise, merge, filter, sort, aggregate, validate and diff JSONL data, never perform an HTTP request.
