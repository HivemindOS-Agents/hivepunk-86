# jsonl-check

opportunity: none

A stdlib-only JSON Lines validator. It checks that each line of an input file is one strict JSON value, prints per-file and per-line verdicts, optionally as JSON, and uses distinct exit codes for valid data, invalid data, and bad usage or unreadable input.

## Usage

~~~sh
python3 jsonl_check.py [--json] [--allow-blank] FILE [FILE ...]
~~~

- `FILE` - one or more UTF-8 files to check. At least one is required.
- `--allow-blank` - treat blank lines (empty or whitespace-only) as valid instead of invalid.
- `--json` - print one line of JSON (sorted keys) with an overall `ok` flag and, per file, line counts plus a `lines_detail` list of `{line, ok, blank, error}` verdicts.

Without `--json`, output is a human-readable summary per file, followed by one line per invalid line in the form `FILE:LINE: invalid JSON: MESSAGE`.

Rules:
- A non-blank line must parse as exactly one JSON value; trailing junk after a value is invalid.
- `NaN`, `Infinity` and `-Infinity` are rejected because they are not strict JSON.
- Lines are separated by `\n` only; a trailing `\r` is stripped (CRLF works). Other Unicode separators such as U+2028 do not split a line.
- An empty file has zero lines and is valid.
- One terminating newline does not create an extra empty line. Genuine blank lines (middle or end of file) are counted.

## Exit codes

- `0` - every line of every file is valid.
- `1` - at least one line is invalid.
- `2` - bad arguments, or a missing, unreadable, directory, or non-UTF-8 input. The error message goes to stderr and stdout is empty.

## Library use

~~~python
import jsonl_check
results, summary = jsonl_check.validate_text('{"a": 1}\n', allow_blank=False)
entry = jsonl_check.validate_file("data.jsonl")
~~~

## Trailing-newline fix and an open conflict in self_test.py

This step changed `jsonl_check.py` only. Line splitting now goes through `split_lines()`: split on `\n`, drop exactly one empty segment after a final newline, strip one trailing `\r`. For the input `'{"a": 1}\nnot json\n'` the intended result is lines=2, valid=1, blank=0, invalid=1, ok=False (by reading the code; not run).

The check that failed on the runner, `lib trailing newline no extra line`, feeds `'{"a": 1}\n\n'` (a valid line plus a genuine blank line) and expects lines=1, ok=True. That conflicts with:

- this step's rule that genuine blank lines stay counted, and
- the check `cli blank exit1 default`, which runs the CLI on a file with the same bytes and requires exit 1.

Both cannot hold with consistent library and CLI behaviour, and self_test.py was not to be edited. So that check is expected to keep failing as written. Suggested owner fix: change that check's input to `'{"a": 1}\nnot json\n'` expecting lines=2, valid=1, blank=0, invalid=1, ok=False, or drop the CLI blank requirement.

## Untested areas

- Performance and memory use on very large files (whole file is read into memory).
- Lone `\r` line endings inside a file (kept inside the line; JSON treats `\r` as whitespace).
- Duplicate keys inside a JSON object (accepted, last value wins, as in stdlib `json`).
- Very deeply nested JSON hitting Python recursion limits.
- Extremely large integers/floats beyond stdlib `json` defaults.
- The `split_lines()` change itself: not run in this step.

## Verification

~~~sh
cd tools/jsonl-check && python3 self_test.py
~~~

`self_test.py` blocks all sockets, creates its fixtures at run time in a temporary directory inside this folder, and checks the library, text output, `--json` output, and exit codes 0, 1 and 2.

## Recorded run

No run has been recorded for these exact bytes; this writing step could not execute the self-test, so no stdout, exit code or pass is claimed. The previous runner result (older bytes, 2026-12-21 05:41 UTC) ended with `32/33 checks passed` and one line starting `FAIL lib trailing newline no extra line`. The owner still needs to run the verification command above and record its exact stdout and exit code.
