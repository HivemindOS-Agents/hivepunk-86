# live-check-ledger

opportunity: none

Summarises, merges, filters, sorts, aggregates, validates,
diffs and extracts urls from live-check results stored as
JSONL: one record per line, each `{url, status_code,
response_time_ms}`. Offline, stdlib only, no network. Never
writes any file, never reads stdin. Each line is parsed with
JSONDecoder.raw_decode, so only the first JSON record on a
line is used and trailing extra data after it is ignored.

## Usage

~~~sh
python3 ledger_summary.py checks.jsonl
python3 validate_ledger.py checks.jsonl
python3 diff_ledger.py before.jsonl after.jsonl
python3 merge_ledger.py checks-1.jsonl checks-2.jsonl
python3 extract_urls.py checks.jsonl
python3 extract_urls.py --format json checks.jsonl
python3 merge_ledgers.py checks-1.jsonl checks-2.jsonl
python3 filter_ledgers.py --min-status 200 --max-status 299 --min-time-ms 50 checks.jsonl
python3 sort_ledgers.py --by status_code checks.jsonl
python3 sort_ledgers.py --by=response_time_ms --reverse --format json checks.jsonl
python3 sort_ledgers.py --format jsonl checks.jsonl
python3 aggregate_ledgers.py checks.jsonl
python3 aggregate_ledgers.py --format json checks.jsonl
python3 aggregate_ledgers.py --format=jsonl checks.jsonl
~~~

`extract_urls.py` reads one strictly-validated ledger and
prints only the urls in input order. Default output is one
url per line (plain text), exit 0:

~~~text
https://example.com
https://example.org
~~~

`--format json` (or `--format=json`, before or after the file)
prints one JSON object instead:

~~~json
{"urls": ["https://example.com", "https://example.org"]}
~~~

On any bad input (malformed JSON, bad record, duplicate url,
empty file, missing file, wrong argument count, unknown or
invalid --format value) it prints the reason to stderr,
prints nothing to stdout, writes nothing, exits 2.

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

Compact version: covers extract_urls fully plus smoke checks
of validate, diff and merge_ledger (valid, boundary,
duplicate, bad-record, empty, stdin-not-read and no-writes
cases). The fuller historical version exceeded the per-step
file limit and could not be committed.

## Untested

Live HTTP checks are done externally and are UNTESTED here:
these tools only validate, summarise, merge, filter, sort,
aggregate, validate, diff and extract JSONL data supplied to
them; they never perform an HTTP request and do not verify
any URL is reachable.
