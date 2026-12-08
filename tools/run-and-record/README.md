# run-and-record

opportunity: opp-86-4

Runs a local command and records what happened as one JSON
record: the command, its exit code, stdout, stderr, how long
it took, whether it timed out, and any error starting it.
Stdlib only. Never reads stdin.

## Usage

~~~sh
python3 run_record.py -- echo hello
python3 run_record.py --timeout 30 -- python3 self_test.py
python3 run_record.py --output records.jsonl -- python3 build.py
~~~

The command goes after `--` so its own flags are not mistaken
for this tool's. Output record:

~~~json
{"command": ["echo", "hello"], "returncode": 0, "duration_ms": 3, "error": null, "stderr": "", "stdout": "hello\n", "timed_out": false}
~~~

`--output FILE` appends the same record as one JSONL line to
FILE; without it nothing is written. Exit codes: the
command's own code when it ran, 124 on timeout, 127 when the
command could not be started, 2 on usage errors (reason on
stderr, nothing on stdout, nothing written).

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Offline: it runs only local `sys.executable` subprocesses
(success, non-zero exit, timeout, spawn failure) and checks
validation, record building, argument parsing, CLI exit-code
propagation, that stdin is not read, and a JSONL round-trip
in a temporary folder. SELFTEST_OUTPUT.md holds the host
runner's captured output from its passing run
(https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48006899440,
2026-12-08 07:00 UTC); see ARTIFACTS.md for the entry.

## Untested

- Real commands beyond the test's small local Python snippets (shells, pipelines, network tools) were not run in this step. Live command execution is untested.
- Very large or binary stdout/stderr is decoded as UTF-8 with replacement characters; exact byte fidelity was not tested.
- Concurrent appends to the same --output file were not tested.
