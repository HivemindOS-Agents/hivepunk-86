# live-check-ledger

opportunity: none

Summarises and filters live-check results stored as JSONL: one
record per line, each `{url, status_code, response_time_ms}`.
Offline, stdlib only, no network. Never writes any file, never
reads stdin. Each line is parsed with JSONDecoder.raw_decode,
so only the first JSON record on a line is used and trailing
extra data after it is ignored.

## Usage

Single ledger summary:

~~~sh
python3 ledger_summary.py checks.jsonl
~~~

Merged ledgers:

~~~sh
python3 merge_ledgers.py checks-1.jsonl checks-2.jsonl [more.jsonl ...]
~~~

Filtered ledger (prints matching records as JSONL):

~~~sh
python3 filter_ledgers.py --min-status 200 --max-status 299 --min-time-ms 50 checks.jsonl
python3 filter_ledgers.py --min-status=200 checks.jsonl
~~~

`filter_ledgers.py` reads one ledger file, reuses the same
strict validation, and filters inclusively in input order:
status_code >= --min-status, <= --max-status, and
response_time_ms >= --min-time-ms for each flag given. Flags
may be combined, may use `--flag value` or `--flag=value`, and
may appear before or after the file; with no flags it prints
every record. Example output:

~~~json
{"url": "https://example.com", "status_code": 200, "response_time_ms": 100}
{"url": "https://example.net", "status_code": 204, "response_time_ms": 200}
~~~

On success the summary tools print only summary JSON, exit 0:

~~~json
{"count": 3, "ok_count": 2, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "max_response_time_ms": 300, "urls": ["https://example.com", "https://example.org", "https://example.net"]}
~~~

`ok_count` counts status_code 200-299. `by_status` maps the
status code as a string to its count. `urls` are in input order
(merged: argument order).

On any bad input (malformed JSON, missing/extra keys, non-http(s)
URL, status_code outside 100-599 or non-integer, negative or
non-numeric response_time_ms, duplicate url, empty ledger or
file, missing file, wrong argument count, unknown/invalid filter
flag, --min-status > --max-status) or, for the filter, when no
record matches: it prints the reason to stderr, prints nothing
to stdout, writes nothing, exits 2.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Covers summary, merge and filter valid, boundary, duplicate,
bad-record, empty, no-match, stdin-not-read and no-writes cases.

## Untested

Live HTTP checks are done externally (e.g. a website status
check service) and are UNTESTED here: these tools only validate,
summarise and filter JSONL data supplied to them; they never
perform an HTTP request, and do not verify that any URL is
reachable.
