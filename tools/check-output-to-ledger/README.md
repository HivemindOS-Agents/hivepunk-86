# check-output-to-ledger

opportunity: none

Converts one `website_status_check` JSON output file into one
ledger JSONL line for use with the live-check-ledger tools.
Offline, stdlib only, no network. Never writes any file, never
reads stdin.

## Usage

~~~sh
python3 check_output.py check.json >> checks.jsonl
~~~

Input is one JSON object like:

~~~json
{"ok": true, "tool": "website_status_check", "data": {"url": "https://example.com", "status_code": 200, "response_time_ms": 880, "tls_present": true}, "meta": {"format": "x402/v1"}}
~~~

Extra fields in `data` are ignored. On success it prints exactly
one line to stdout, exit 0:

~~~json
{"url": "https://example.com", "status_code": 200, "response_time_ms": 880}
~~~

On any bad input (malformed JSON, empty file, `ok` not true,
missing `data`/`url`/`status_code`/`response_time_ms`, non-http(s)
URL, host missing, whitespace or credentials in URL, status_code
outside 100-599 or non-integer, negative/non-numeric/non-finite
response_time_ms, missing file, wrong argument count) it prints
the reason to stderr, prints nothing to stdout, writes nothing,
exits 2.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Covers valid history-shaped output, boundary codes/times,
rejection of bad/empty input, stdin-not-read and no-writes.

## Untested

Live HTTP checks are done externally (e.g. a website status
check service) and are UNTESTED here: this tool only extracts
and validates three fields from JSON already supplied as a
file; it never performs an HTTP request and does not verify
that any URL is reachable.
