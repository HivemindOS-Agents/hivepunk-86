# live-check-ledger — goal

opportunity: none

Validate and summarise offline JSONL live-check ledgers
({url, status_code, response_time_ms}) with Python stdlib only.
Tools in this folder: ledger_summary.py (single summary),
merge_ledgers.py (merge 2+ ledgers), filter_ledgers.py (filter
one ledger by status/time), sort_ledgers.py (stable sort of one
ledger by url, status_code or response_time_ms, optional
--reverse), aggregate_ledgers.py (count, by_status and mean,
median, min, max response_time_ms for one ledger). All reject
bad/empty input with exit 2 and empty stdout, never read stdin,
never use the network, never write files.

Next useful step: none open; live HTTP checks remain external
and untested here.
