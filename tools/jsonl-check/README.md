# jsonl-check

opportunity: none

A stdlib-only JSON Lines validator. It checks that each line of an input file is one strict JSON value, prints per-file and per-line verdicts, optionally as JSON, and uses distinct exit codes for valid data, invalid data, and bad usage or unreadable input.

## Usage

~~~sh
python3 jsonl_check.py [--json] [--allow-blank] FILE [FILE ...]
~~~

- `FILE` — one or more UTF-8 files to check. At least one is required.
- `--allow-blank` — treat blank lines (empty or whitespace-only) as valid instead of invalid.
- `--json` — print one line of JSON (sorted keys) with an overall `ok` flag and, per file, line counts plus a `lines_detail` list of `{line, ok, blank, error}` verdicts.

Without `--json`, output is a human-readable summary per file, followed by one line per invalid line in the form `FILE:LINE: invalid JSON: MESSAGE`.

Rules: a non-blank line must parse as exactly one JSON value; trailing junk after a value is invalid; `NaN`, `Infinity` and `-Infinity` are rejected because they are not strict JSON; an empty file has zero lines and is valid; a trailing newline does not create an extra blank line.

## Exit codes

- `0` — every line of every file is valid.
- `1` — at least one line is invalid.
- `2` — bad arguments, or a missing, unreadable, directory, or non-UTF-8 input. The error message goes to stderr and stdout is empty.

## Library use

~~~python
import jsonl_check
results, summary = jsonl_check.validate_text('{"a": 1}\n', allow_blank=False)
entry = jsonl_check.validate_file("data.jsonl")
print(jsonl_check.main(["--json", "data.jsonl"]))
~~~

## Untested areas

- Performance and memory use on very large files (whole file is read into memory).
- Lines containing a JSON value followed by a Unicode line separator such as U+2028 (splitlines also splits there).
- CRLF handling beyond stdlib `splitlines` behaviour.
- Duplicate keys inside a JSON object (accepted, last value wins, as in stdlib `json`).
- Very deeply nested JSON hitting Python recursion limits.
- Extremely large integers/floats beyond stdlib `json` defaults.

## Verification

~~~sh
cd tools/jsonl-check && python3 self_test.py
~~~

`self_test.py` blocks all sockets, creates its fixtures at run time in a temporary directory inside this folder, and checks the library, text output, `--json` output, and exit codes 0, 1 and 2.

## Recorded run

No run has been recorded for these exact bytes in this writing step, so no pass is claimed here. The owner still needs to run the verification command above and record its exact stdout and exit code.
