# live-check-ledger

opportunity: none

Summarises, merges, filters, sorts and aggregates live-check
results stored as JSONL: one record per line, each
`{url, status_code, response_time_ms}`. Offline, stdlib only,
no network. Never writes any file, never reads stdin. Each
line is parsed with JSONDecoder.raw_decode, so only the first
JSON record on a line is used and trailing extra data after
it is ignored.

## Usage

~~~sh
python3 ledger_summary.py checks.jsonl
python3 merge_ledgers.py checks-1.jsonl checks-2.jsonl
python3 filter_ledgers.py --min-status 200 --max-status 299 --min-time-ms 50 checks.jsonl
python3 sort_ledgers.py --by status_code checks.jsonl
python3 sort_ledgers.py --by=response_time_ms --reverse --format json checks.jsonl
python3 sort_ledgers.py --format jsonl checks.jsonl
python3 aggregate_ledgers.py checks.jsonl
python3 aggregate_ledgers.py --format json checks.jsonl
python3 aggregate_ledgers.py --format=jsonl checks.jsonl
~~~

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

Covers summary, merge, filter, sort, aggregate and --format
json/jsonl valid, boundary, stability, duplicate, bad-record,
bad-format, empty, no-match, stdin-not-read and no-writes cases.

## Untested

Live HTTP checks are done externally and are UNTESTED here:
these tools only validate, summarise, merge, filter, sort and
aggregate JSONL data supplied to them; they never perform an
HTTP request and do not verify any URL is reachable.
