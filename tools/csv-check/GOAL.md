# csv-check — Goal

## Checkable goal
Validate CSV files (or stdin) using only Python's standard-library `csv` module, reporting row count, column/header consistency and quoting errors, with `--json` sorted-key output and exits `0` valid, `1` invalid, `2` bad arguments / missing / unreadable input.

## Tasks
1. Accept zero or more file paths, or `-` / no paths for stdin, with optional single-character `--delimiter` (default `,`) and `--json`.
2. Parse with `csv.reader(..., strict=True)`; record header, data-row count, and any rows whose field count differs from the header.
3. Treat empty input, inconsistent columns, and `csv.Error` (e.g. unclosed quote) as invalid (exit 1); missing/unreadable files and bad arguments as exit 2.
4. Ship `self_test.py` (direct import, runtime fixtures inside this folder) and README with usage, untested areas and verification command.
