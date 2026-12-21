# jsonl-check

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
- `NaN`, `Infinity` and `-Infinity` are rejected (not strict JSON).
- Lines are separated by `\n` only; a trailing `\r` is stripped (CRLF works). Other Unicode separators such as U+2028 do not split a line.
- An empty file has zero lines and is valid.
- `validate_text` strips trailing blank segments after the final newline before validation, so trailing blank lines are not counted as lines there.
- `validate_file`/CLI do not strip: genuine blank lines anywhere, including at end of file, are counted. A file with bytes `'{"a": 1}\n\n'` is invalid by default (exit 1) and valid with `--allow-blank` (exit 0). Blank lines in the middle of a text are counted by both paths.

## Exit codes

- `0` - every line of every file is valid.
- `1` - at least one line is invalid.
- `2` - bad arguments, or a missing, unreadable, directory, or non-UTF-8 input. Error on stderr, stdout empty.

## Library use

~~~python
import jsonl_check
results, summary = jsonl_check.validate_text('{"a": 1}\n\n')  # lines=1, ok=True
entry = jsonl_check.validate_file("data.jsonl")  # strict: trailing blank counted
~~~

## Untested areas

- Performance/memory on very large files (whole file read into memory).
- Lone `\r` endings (kept inside line; JSON treats `\r` as whitespace).
- Duplicate keys (accepted, last wins, as in stdlib `json`).
- Deeply nested JSON hitting recursion limits; extremely large numbers.
- This change: by reading code only, not run in this writing step.

## Verification

~~~sh
cd tools/jsonl-check && python3 self_test.py
~~~

## Recorded run

No run has been recorded for these exact bytes in this step; this writing step could not execute the self-test, so no stdout, exit code or pass is claimed. Previous supplied runner result for prior bytes: 32/33 passed, `FAIL lib trailing newline no extra line :: {'lines': 2, 'valid': 1, 'blank': 1, 'invalid': 1, 'ok': False}`. Owner must run the command above alone and record exact stdout/exit here and in ARTIFACTS.md.
