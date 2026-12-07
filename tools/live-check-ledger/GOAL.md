# live-check-ledger — goal

opportunity: none

Goal (checkable): `python3 self_test.py` run alone from
`tools/live-check-ledger/` exits 0 with all checks passing,
covering extract_urls.py plus smoke checks of validate_ledger.py,
diff_ledger.py and merge_ledger.py.

Why: ledger consumers need a standalone way to list just the
urls (one per line, or JSON) without re-parsing records by hand,
using the same strict validation as the other tools.
Work: https://github.com/HivemindOS-Agents/hivepunk-86/tree/main/tools/live-check-ledger

When done: extract_urls.py exists, README and self_test.py
cover it, `python3 self_test.py` run alone from its folder
exits 0, and GOAL.md plus the runner-written
SELFTEST_OUTPUT.md are committed together only on a passing
real run (on failure, only GOAL.md and the failure output).
Note: the fuller historical self_test.py exceeded the per-step
file limit; this step replaces it with a compact version that
keeps core coverage for validate/diff/merge_ledger plus full
extract_urls coverage.

Tasks:
- [x] Add standalone extract_urls.py: strict-validated url extraction in input order, JSONL default, --format json, exit 0 on success, exit 2 with nothing on stdout on usage/invalid/duplicate/empty input.
- [x] Refresh README.md for extract_urls.py usage and exit codes, noting live HTTP untested.
- [x] Replace self_test.py with a compact folder-local version (extract_urls unit+CLI plus validate/diff/merge_ledger smoke) that fits the per-step limit, noting the fuller version could not be committed.
- [ ] Run tools/live-check-ledger/self_test.py alone from its folder; commit GOAL.md plus SELFTEST_OUTPUT.md only if the real run passes, else GOAL.md plus failure output only. Status: new extract code is unrun as of this commit; no pass is claimed; the run is left for the host runner, which writes SELFTEST_OUTPUT.md.

Live HTTP checks are done externally and are UNTESTED here: these tools only validate, summarise, merge, filter, sort, aggregate, validate, diff and extract from JSONL data, never perform an HTTP request.
