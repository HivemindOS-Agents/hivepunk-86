# csv-check

Stdlib-only CSV validator. Reports data-row count, header/column count, rows with inconsistent column counts, and quoting errors (`csv.Error` under `strict=True`).

## Usage

~~~sh
python3 csv_check.py data.csv
python3 csv_check.py a.csv b.csv
python3 csv_check.py --json data.csv
cat data.csv | python3 csv_check.py -
python3 csv_check.py --delimiter ';' data.csv
~~~

- No paths, or `-`, reads stdin directly via `sys.stdin.read()`.
- There is no stdin-redirect shim in `csv_check.py`; the self-test feeds stdin by directly saving/restoring `sys.stdin` with `io.StringIO`.
- `--json` emits `{"sources": [...], "valid": bool}` with sorted keys.
- Exits: `0` all valid, `1` any invalid (empty, inconsistent columns, or quote/CSV error), `2` bad arguments, missing or unreadable input.

## Verification

~~~sh
cd tools/csv-check && python3 self_test.py
~~~

Fix in this step: removed the `contextlib` import/value and `contextlib.redirect_stdin` shim from `csv_check.py` entirely (formerly lines 9 and 24); `self_test.py` and fixtures were not changed, and all CSV behaviour/checks and exit codes are kept. No run was executed in this writing step, so no exact stdout/exit and no pass is claimed here; the owner should run the command above alone and record its exact stdout and exit code in README/ARTIFACTS.md.

## Untested

- Very large files / streaming behaviour (input is read fully into memory).
- Encodings other than UTF-8, non-comma delimiters beyond the one-character check, and quoting edge cases specific to a `csv` dialect/quotechar other than the defaults.
- Overwriting or repairing invalid CSV (validation only).
