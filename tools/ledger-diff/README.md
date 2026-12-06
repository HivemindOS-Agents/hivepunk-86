# ledger-diff

opportunity: none

Compares two live-check JSONL ledgers by url and reports what
changed between them. Offline, stdlib only, no network. Never
writes any file, never reads stdin.

## Usage

~~~sh
python3 ledger_diff.py before.jsonl after.jsonl
~~~

Each file has one record per line:
`{"url": ..., "status_code": ..., "response_time_ms": ...}`
Lines are parsed with JSONDecoder.raw_decode, so only the first
JSON record on a line is used and trailing extra data is ignored.
Both files must validate under the same strict rules as the
live-check-ledger tools: http/https URL with host, no whitespace
or credentials; integer status_code 100-599; finite non-negative
response_time_ms; exactly those three keys; no duplicate urls;
neither file empty.

On success it prints only the diff JSON to stdout, exit 0:

~~~json
{"added": ["https://new.example"], "removed": ["https://gone.example"], "changed": [{"url": "https://shift.example", "from": {"status_code": 200, "response_time_ms": 100}, "to": {"status_code": 500, "response_time_ms": 100}}], "unchanged_count": 1}
~~~

`added` lists urls only in the second file (second-file order),
`removed` urls only in the first file (first-file order),
`changed` lists urls in both files whose status_code or
response_time_ms differ (first-file order) with before/after
values, and `unchanged_count` counts urls in both files with
identical status and time.

On any bad input (malformed JSON, bad record, duplicate url,
empty file, missing file, wrong argument count) it prints the
reason to stderr, prints nothing to stdout, writes nothing,
exits 2.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Covers valid diff, ordering, identical/disjoint ledgers,
rejection of duplicate/bad/empty input, stdin-not-read and
no-writes.

## Untested

Live HTTP checks are done externally (e.g. a website status
check service) and are UNTESTED here: this tool only compares
JSONL data already supplied as files; it never performs an
HTTP request and does not verify that any URL is reachable.
