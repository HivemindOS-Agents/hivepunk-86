# live-check-ledger

opportunity: none

Summarises, merges, filters, sorts, aggregates, validates and
diffs live-check results stored as JSONL: one record per line,
each `{url, status_code, response_time_ms}`. Offline, stdlib
only, no network. Never writes any file, never reads stdin.
Each line is parsed with JSONDecoder.raw_decode, so only the
first JSON record on a line is used and trailing extra data
after it is ignored.

## Usage

~~~sh
python3 ledger_summary.py checks.jsonl
python3 validate_ledger.py checks.jsonl
python3 diff_ledger.py before.jsonl after.jsonl
python3 merge_ledger.py checks-1.jsonl checks-2.jsonl
python3 merge_ledgers.py checks-1.jsonl checks-2.jsonl
python3 filter_ledgers.py --min-status 200 --max-status 299 --min-time-ms 50 checks.jsonl
python3 sort_ledgers.py --by status_code checks.jsonl
python3 sort_ledgers.py --by=response_time_ms --reverse --format json checks.jsonl
python3 sort_ledgers.py --format jsonl checks.jsonl
python3 aggregate_ledgers.py checks.jsonl
python3 aggregate_ledgers.py --format json checks.jsonl
python3 aggregate_ledgers.py --format=jsonl checks.jsonl
~~~

`merge_ledger.py` reads two or more ledgers and merges them by
url keeping the last record: files are processed in argument
order and lines in file order, so a later record for a url
overwrites an earlier one. Each file must validate on its own
under the same strict rules as the other tools (a url repeated
within one file is invalid; a url repeated across files is the
merge case). Merged urls keep first-appearance order. On
success it prints only the summary JSON, exit 0:

~~~json
{"count": 4, "ok_count": 2, "by_status": {"200": 1, "204": 1, "404": 1, "500": 1}, "mean_response_time_ms": 200.0, "max_response_time_ms": 300, "urls": ["https://example.com", "https://example.org", "https://example.net", "https://example.io"]}
~~~

This is the same summary shape as `ledger_summary.py` applied
to the merged records. On any bad input (fewer than two files,
malformed JSON, bad record, duplicate url within a file, empty
file, missing file, flag-like argument) it prints the reason to
stderr, prints nothing to stdout, writes nothing, exits 2.
Note: `merge_ledgers.py` (plural) is the older merger that
rejects cross-file duplicates; `merge_ledger.py` is the
last-wins merger.

`diff_ledger.py` reads two ledgers and compares them by url.
Both must validate under the same strict rules as the other
tools. On success it prints only the diff JSON, exit 0:

~~~json
{"added": ["https://new.example"], "removed": ["https://gone.example"], "changed": [{"url": "https://shift.example", "from": {"status_code": 200, "response_time_ms": 100}, "to": {"status_code": 500, "response_time_ms": 100}}], "unchanged_count": 1}
~~~

`added` lists urls only in the second file (second-file order),
`removed` urls only in the first file (first-file order),
`changed` lists urls in both files whose status_code or
response_time_ms differ (first-file order) with before/after
values, and `unchanged_count` counts urls in both files with
identical status and time. On any bad input (malformed JSON,
bad record, duplicate url, empty file, missing file, wrong
argument count) it prints the reason to stderr, prints nothing
to stdout, writes nothing, exits 2.

`validate_ledger.py` reads one ledger and checks every line:
it must parse and have exactly the required fields under the
same strict rules as the other tools. Blank lines and urls
repeated on a later line are invalid on that line. It prints
only a count summary JSON, exit 0 when every line is valid:

~~~json
{"file": "checks.jsonl", "line_count": 3, "valid_count": 3, "invalid_count": 0, "by_status": {"200": 1, "204": 1, "404": 1}, "urls": ["https://example.com", "https://example.org", "https://example.net"], "errors": []}
~~~

When any line is invalid (including an empty file) it prints
the same report with per-line `errors` (`{"line": ..., "error": ...}`)
and exits 2. Usage errors (missing/extra/flag arguments, missing
or unreadable file) print the reason to stderr, print nothing to
stdout, write nothing, and exit 2.

`filter_ledgers.py` reads one ledger, reuses strict validation,
and filters inclusively in input order by status_code and/or
response_time_ms. Flags may use `--flag value` or `--flag=value`,
before or after the file; no flags prints every record.

`sort_ledgers.py` reads one ledger, reuses strict validation,
and sorts stably by `--by url|status_code|response_time_ms`
(default url; `--by value` or `--by=value`), optional bare
`--reverse`, and `--format json|jsonl` (default jsonl).
Default JSONL output is unchanged: one record per line.
`--format json` prints one JSON object, `{"records": [...]}`
with the sorted records in order. `--format jsonl` prints JSONL.
Example JSONL:

~~~json
{"url": "https://example.com", "status_code": 200, "response_time_ms": 100}
{"url": "https://example.net", "status_code": 204, "response_time_ms": 200}
~~~

`aggregate_ledgers.py` reads one ledger, reuses strict
validation, and prints only aggregate JSON, exit 0:

~~~json
{"count": 3, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "max_response_time_ms": 300, "median_response_time_ms": 200, "min_response_time_ms": 100}
~~~

Median is the middle response_time_ms after sorting (mean of
the two middles for an even count). `--format json` (default)
prints that single JSON object unchanged (pretty). `--format
jsonl` prints it as one compact JSON line. Flags may use
`--format value` or `--format=value`, before or after the file.

On success summary tools print only summary JSON, exit 0:

~~~json
{"count": 3, "ok_count": 2, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "max_response_time_ms": 300, "urls": ["https://example.com", "https://example.org", "https://example.net"]}
~~~

On bad input (malformed JSON, missing/extra keys, non-http(s)
URL, status outside 100-599, negative/non-numeric time,
duplicate url, empty ledger/file, missing file, wrong argument
count, unknown/invalid flag, invalid --by/--format value,
filter --min-status > --max-status, filter with no matches) it
prints the reason to stderr, prints nothing to stdout, writes
nothing, exits 2.

## Test

~~~sh
python3 self_test.py
~~~

Covers summary, validate, diff, merge_ledger, merge, filter,
sort, aggregate and --format json/jsonl valid, boundary,
stability, ordering, last-wins, duplicate, bad-record,
bad-format, empty, no-match, stdin-not-read and no-writes cases.

## Untested

Live HTTP checks are done externally and are UNTESTED here:
these tools only validate, summarise, merge, filter, sort,
aggregate, validate and diff JSONL data supplied to them; they
never perform an HTTP request and do not verify any URL is
reachable.
