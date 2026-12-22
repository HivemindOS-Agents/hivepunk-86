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

Fix: self_test.py no longer uses contextlib.redirect_stdin (which does not exist); stdin is fed via io.StringIO assigned to sys.stdin with save/restore, keeping all csv checks and direct import. No run was executed in the step that wrote this fix, so no pass or exact stdout/exit is claimed here; the owner should run the command above alone and record its exact stdout and exit code.

## Untested

- Very large files / streaming behaviour (input is read fully into memory).
- Encodings other than UTF-8, non-comma delimiters beyond the one-character check, and quoting edge cases specific to a `csv` dialect/quotechar other than the defaults.
- Overwriting or repairing invalid CSV (validation only).
