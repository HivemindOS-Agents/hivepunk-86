# csv-check

opportunity: none

Stdlib-only CSV validator. Reports data-row count, header/column count, rows with inconsistent column counts, and quoting errors (`csv.Error` under `strict=True`).

## Usage

~~~sh
python3 csv_check.py data.csv
python3 csv_check.py a.csv b.csv
python3 csv_check.py --json data.csv
cat data.csv | python3 csv_check.py -
python3 csv_check.py --delimiter ';' data.csv
~~~

- No paths, or `-`, reads stdin.
- `--json` emits `{"sources": [...], "valid": bool}` with sorted keys.
- Exits: `0` all valid, `1` any invalid (empty, inconsistent columns, or quote/CSV error), `2` bad arguments, missing or unreadable input.

## Verification

~~~sh
cd tools/csv-check && python3 self_test.py
~~~

Fix: csv_check.py now adds a stdlib-compatible `contextlib.redirect_stdin` shim if missing, implemented by saving `sys.stdin`, installing the caller-supplied stdin (e.g. `io.StringIO`), and restoring the old stdin on exit. `self_test.py` and its fixtures were not changed, and all CSV behavior/checks are kept. No run was executed in the step that wrote this fix, so no pass or exact stdout/exit is claimed here; the owner should run the command above alone and record its exact stdout and exit code.

## Untested

- Very large files / streaming behaviour (input is read fully into memory).
- Encodings other than UTF-8, non-comma delimiters beyond the one-character check, and quoting edge cases specific to a `csv` dialect/quotechar other than the defaults.
- Overwriting or repairing invalid CSV (validation only).
- The `redirect_stdin` shim on a Python version that already provides it (shim is only installed when missing).
