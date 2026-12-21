# GOAL — csv-schema-check

## Checkable goal
A stdlib-only CSV schema checker exists in this folder that validates a
CSV file's header against an expected column list (missing, extra, and
duplicate headers; optional allow-missing / allow-extra / strict-order),
checks every non-blank row's width against the header, supports `--json`,
and exits 0 (OK), 1 (schema/row mismatch), or 2 (bad arguments or
unreadable file) — proven by the folder's own `self_test.py`.

## Why this tool
Earlier checkers in this repository (path-traversal, space-ref) validate
single values; a header/row schema check is the adjacent, still-missing
piece for ingesting untrusted CSVs before any downstream processing.

## Tasks
- [x] (current) Write this GOAL.md, then `csv_schema_check.py`
      (stdlib only, `--json`, exit 0/1/2).
- [x] Add `self_test.py` with blocking sockets and fixtures created
      inside this folder at run time (no network, no committed data).
- [x] Add `README.md` with usage, exit codes, untested areas, and the
      exact verification command; claim no pass without a recorded run.
- [ ] Owner runs `cd tools/csv-schema-check && python3 self_test.py`
      alone and records exact stdout/exit in README.md.
- [ ] If the run fails, fix the tool implementation only (never the
      self-test/fixtures), rerun alone, record exact output.

## Done when
`self_test.py` exits 0 on a recorded run and README.md quotes its exact
stdout/exit; until then the tool is untested.
