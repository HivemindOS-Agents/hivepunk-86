# live-check-ledger

opportunity: none

Summarises live-check results stored as JSONL: one record per
line, each `{url, status_code, response_time_ms}`. Offline,
stdlib only, no network. Never writes any file, never reads
stdin. Each line is parsed with JSONDecoder.raw_decode, so only
the first JSON record on a line is used and trailing extra
data after it is ignored.

## Usage

~~~sh
python3 ledger_summary.py checks.jsonl
~~~

Reads exactly one JSONL file argument. On success prints only
the summary JSON to stdout, exit 0:

~~~json
{"count": 3, "ok_count": 2, "by_status": {"200": 1, "204": 1, "404": 1}, "mean_response_time_ms": 200.0, "max_response_time_ms": 300, "urls": ["https://example.com", "https://example.org", "https://example.net"]}
~~~

`ok_count` counts status_code 200-299. `by_status` maps the
status code as a string to its count. `urls` are in input order.

On any bad input (malformed JSON, missing/extra keys, non-http(s)
URL, status_code outside 100-599 or non-integer, negative or
non-numeric response_time_ms, duplicate url, empty ledger,
missing file, wrong argument count) it prints the reason to
stderr, prints nothing to stdout, writes nothing, exits 2.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Covers valid, trailing-extra-data, duplicate, bad-record, empty,
stdin-not-read and no-writes cases.

## Untested

Live HTTP checks are done externally (e.g. a website status
check service) and are UNTESTED here: this tool only validates
and summarises JSONL data supplied to it; it never performs an
HTTP request, and does not verify that any URL is reachable.
