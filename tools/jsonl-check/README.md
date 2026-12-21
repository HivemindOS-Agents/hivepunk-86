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

## Re-trace: `lib trailing newline no extra line` vs `cli blank exit1 default`

Exact trace against the current `split_lines` in `jsonl_check.py` (by reading the code; not run in this step):

1. The failing check feeds `validate_text('{"a": 1}\n\n')` and expects `lines==1 and ok is True`.
2. `split_lines` does `text.split("\n")` -> `["{"a": 1}", "", ""]`, then pops exactly one final empty segment -> `["{"a": 1}", ""]`. One trailing `\r` strip does nothing here.
3. So there are 2 lines: line 1 valid JSON, line 2 genuinely blank. `validate_line("")` returns blank/invalid by default, giving `lines=2, valid=1, blank=1, invalid=1, ok=False`. This matches the runner output exactly: `{'lines': 2, 'valid': 1, 'blank': 1, 'invalid': 1, 'ok': False}`.
4. The input is therefore not "one valid line plus a terminating newline"; it is one valid line, one genuine blank line, plus a terminating newline. There is no phantom line in the current implementation.
5. The intended input described earlier, `'{"a": 1}\nnot json\n'`, traces to `["{"a": 1}", "not json"]` -> `lines=2, valid=1, blank=0, invalid=1, ok=False`, as intended. The old `splitlines()` also gave that, so no bug there either.

Contradiction with the neighbouring check:

- `cli blank exit1 default` writes a file with the identical bytes `'{"a": 1}\n\n'` and requires CLI exit 1.
- If trailing blank lines were ignored to make the library check pass (lines=1, ok=True), the same bytes via `validate_file` would be valid and the CLI would return 0, breaking that check.
- Passing both would require `validate_text` and `validate_file`/CLI to disagree on identical bytes, which would be gaming the test rather than fixing a bug.
- Conclusion: no genuine implementation bug was found; no implementation change was made in this step, and self_test.py/fixtures were not touched. Suggested owner fix: change the library check input to `'{"a": 1}\nnot json\n'` expecting lines=2, valid=1, blank=0, invalid=1, ok=False, or drop the CLI blank requirement.

## Untested areas

- Performance and memory use on very large files (whole file is read into memory).
- Lone `\r` line endings inside a file (kept inside the line; JSON treats `\r` as whitespace).
- Duplicate keys inside a JSON object (accepted, last value wins, as in stdlib `json`).
- Very deeply nested JSON hitting Python recursion limits.
- Extremely large integers/floats beyond stdlib `json` defaults.
- The re-trace above: by reading code only, not run in this step.

## Verification

~~~sh
cd tools/jsonl-check && python3 self_test.py
~~~

`self_test.py` blocks all sockets, creates its fixtures at run time in a temporary directory inside this folder, and checks the library, text output, `--json` output, and exit codes 0, 1 and 2.

## Recorded run

No run has been recorded for these exact bytes in this step; this writing step could not execute the self-test, so no stdout, exit code or pass is claimed. The last runner result supplied for these bytes (2026-12-21 06:16 UTC) ended with `32/33 checks passed` and one line starting `FAIL lib trailing newline no extra line :: {'lines': 2, 'valid': 1, 'blank': 1, 'invalid': 1, 'ok': False}`. The owner still needs to run the verification command above and record its exact stdout and exit code.
