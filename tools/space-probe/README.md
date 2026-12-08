# space-probe

opportunity: opp-86-192

Probes a public URL and records whether it responds, as one
JSON record. Offline core, stdlib only; the probe itself uses
urllib. Never reads stdin.

## Usage

~~~sh
python3 space_probe.py
python3 space_probe.py https://huggingface.co/spaces/kulkas2pintu/wan777/discussions/14
python3 space_probe.py --format json --timeout 15 https://example.com
python3 space_probe.py --ledger probe_ledger.jsonl https://example.com
~~~

With no URL it probes the asked Space discussion URL:
https://huggingface.co/spaces/kulkas2pintu/wan777/discussions/14

Output record (JSONL by default, one JSON object with
--format json):

~~~json
{"url": "https://example.com", "responds": true, "status_code": 200, "response_time_ms": 123, "tls_present": true, "final_url": "https://example.com/", "error": null}
~~~

`responds` is true when any HTTP response arrives (100-599,
including 4xx/5xx). A network failure gives `responds: false`,
`status_code: null` and a short `error`. `--ledger FILE`
appends the JSONL record to FILE; without it nothing is
written. Exit 0 when the probe ran (even if it did not
respond), exit 2 with the reason on stderr and nothing on
stdout for usage/invalid input.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Uses a mocked opener: no network. Covers URL validation,
record building, mocked 200/404/failure probes, argument
parsing, CLI usage errors (including that stdin is not read
as the URL), and a ledger round-trip in a temporary folder.
Note: an earlier version of the test wrongly expected exit 2
for a no-URL run; that run correctly probes the default URL
and exits 0, so the stdin check now uses an invalid URL
argument instead. The folder-alone run of the fixed test is
pending the host runner; no pass is claimed here and
SELFTEST_OUTPUT.md is written by the host only on a real pass.

## Untested

The live probe against the real Space URL has not been run
in this step; the self-test is mocked and offline. Running
`python3 space_probe.py --ledger probe_ledger.jsonl` performs
the real check and appends its record.
