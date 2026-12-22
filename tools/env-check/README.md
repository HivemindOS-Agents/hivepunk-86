# env-check

opportunity: none

Stdlib-only validator for `.env` files and stdin.

## Usage

~~~sh
cd tools/env-check
python3 env_check.py path/to/file.env
python3 env_check.py --json path/to/file.env
cat file.env | python3 env_check.py
python3 env_check.py            # reads stdin
python3 env_check.py -          # reads stdin explicitly
~~~

## Rules checked

- Blank lines and lines whose first non-space character is `#` are ignored.
- Every other line must be `KEY=VALUE`. Keys must match `[A-Za-z_][A-Za-z0-9_]*`; an optional `export ` prefix is allowed.
- Values may be unquoted, empty, single-quoted or double-quoted. A value starting with a quote must end with the same quote, otherwise it is invalid.
- Duplicate keys are invalid; the error names the first definition line.
- Invalid lines are reported with their 1-based line number.

## Output and exit codes

- Without `--json`: `<source>: valid (N keys)` on success, or one `<source>:<line>: <message>` line per error.
- With `--json`: one JSON object with sorted keys (`source`, `valid`, `keys`, `key_count`, `duplicates`, `errors`, `line_count`).
- Exit `0`: valid. Exit `1`: invalid content. Exit `2`: bad arguments, missing or unreadable file (error on stderr, no traceback; `main()` returns the code instead of raising `SystemExit` for argument errors, and catches `OSError`/`UnicodeError` when reading a missing/unreadable file).

## Self-test

~~~sh
cd tools/env-check && python3 self_test.py
~~~

The self-test imports `env_check` directly, builds fixtures at runtime in a temporary directory inside this folder, and checks valid/invalid files, quoted values, duplicates, line numbers, JSON sorted keys, stdin, and exit codes 0/1/2.

## Untested / verification

- Verification: not run in the writing step, so no exact stdout/exit and no pass is claimed. Owner: run `cd tools/env-check && python3 self_test.py` alone and record its exact stdout/exit in README/ARTIFACTS.md before claiming a pass.
- Untested: inline comments after unquoted values (treated as part of the value), multiline quoted values, `.env` files in non-UTF-8 encodings (reported unreadable, exit 2), and very large files.
