# csv-schema-check

opportunity: none

Stdlib-only CSV schema checker: validates a CSV file's header against an
expected column list and checks every non-blank row's width against the
header. No network access; everything is read from the local file given.

## Usage

```
python3 csv_schema_check.py FILE --expected col1,col2,... [options]
```

Options:

- `--json` — print one JSON object (sorted keys) with `ok`, `header`,
  `expected`, `missing`, `extra`, `duplicates`, `order_ok`, `problems`,
  `rows_checked`, and `row_errors` (`{line, fields, expected_fields}`).
- `--allow-extra` — tolerate header columns not in `--expected`.
- `--allow-missing` — tolerate `--expected` columns absent from the header.
- `--strict-order` — require the header to equal `--expected` exactly, in order.

By default both missing and extra columns are failures, header order is
reported (`order_ok`) but not enforced, duplicate header names fail, and
blank lines in the data are skipped. Files are read as UTF-8 with an
optional BOM (`utf-8-sig`); header names are stripped of surrounding
whitespace before comparison.

Examples:

```
python3 csv_schema_check.py data.csv --expected id,name,email
python3 csv_schema_check.py data.csv --expected id,name --allow-extra --json
```

## Exit codes

- `0` — header matches (under the given options) and all rows have the
  header's width.
- `1` — schema mismatch (missing/extra/duplicate/order, or an empty file
  with no header) or at least one row with the wrong width.
- `2` — bad arguments (missing `FILE`/`--expected`, unknown option, empty
  or duplicate `--expected` entries) or the file is missing, unreadable,
  or not valid UTF-8. Stdout is empty; the error is on stderr.

## Verification

```
cd tools/csv-schema-check && python3 self_test.py
```

`self_test.py` blocks sockets, creates its CSV fixtures at run time in a
temporary directory inside this folder, and checks library, text, JSON,
and exit 0/1/2 behaviour. It exits 0 only when every check passes.

## Recorded run

No run has been recorded for these bytes yet. This writing step could not
execute `self_test.py`, so no stdout, exit code, or pass is claimed here.
The owner should run the verification command above alone and paste its
exact stdout/exit code into this section.

## Untested areas

- Encodings other than UTF-8/UTF-8-with-BOM (e.g. Latin-1) — reported as
  exit 2, not decoded.
- CSV dialects other than the stdlib default (delimiter sniffing,
  `;`-separated files) and very large files (whole file is streamed row
  by row, but nothing here benchmarks memory use).
- Embedded newlines inside quoted fields count as one logical row via
  `csv.reader`; the reported `line` is the logical row number, not the
  physical line in that case.
- Header name comparison is exact and case-sensitive.
