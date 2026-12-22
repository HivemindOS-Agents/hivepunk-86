# tsv-check

opportunity: none

Stdlib-only validator for TSV (tab-separated values) files or stdin.

## What it does

- Splits each line on tab only. Quoting is not special: quotes are ordinary characters, so a tab inside quotes still separates fields.
- The first non-blank row sets the expected column count; every later row must have the same number of fields. Mismatches are reported with their 1-based line number.
- Blank lines (empty lines, including a trailing blank line) are errors. A final newline alone is not a blank line. Empty input is invalid.
- Empty fields (adjacent, leading or trailing tabs) are allowed when the count is consistent.
- `--json` prints the result with sorted keys.

## Usage

~~~sh
python3 tsv_check.py data.tsv
python3 tsv_check.py --json data.tsv
cat data.tsv | python3 tsv_check.py
cat data.tsv | python3 tsv_check.py --json
~~~

Human output for a valid input: `OK: <source>: <rows> rows, <columns> columns`.
For an invalid input: `INVALID: <source>: <n> error(s)` followed by one `line X: message` per error.

JSON output (sorted keys) has the fields `columns`, `errors` (list of `line`/`message`), `ok`, `rows`, and `source`.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Valid TSV |
| 1 | Invalid TSV |
| 2 | Bad arguments, or missing/unreadable input file or stdin (message to stderr, no traceback) |

## Untested

- Reading from a real terminal/pipe stdin through `main()` (the self-test exercises the stdin source label via `validate_text` and file input via `main()`; it does not feed stdin to `main()`).
- Very large files (whole input is read into memory), non-UTF-8 encodings beyond the unreadable-input path, CRLF files beyond Python's universal-newline handling, and TSV dialects with quoting or escape rules (quoting is intentionally not special here).
- No run was executed in the writing step, so no stdout/exit/pass is claimed here.

## Verification

Run alone in this folder:

~~~sh
cd tools/tsv-check && python3 self_test.py
~~~

The self-test imports `tsv_check` directly, creates fixtures at runtime in a temporary directory inside this folder, checks valid/invalid/blank-line/empty/quoting-not-special cases and exit codes 0, 1 and 2 (including `--json` sorted keys and a missing file), prints `self_test: all checks passed` and exits 0 only when every check passes. Record its exact stdout/exit after running it; HivemindOS also runs it after commit.
