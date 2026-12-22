# toml-check — Goal

## Checkable goal
Provide a stdlib-only TOML validator, `toml_check.py`, that validates one or more TOML files or standard input via `tomllib`, reports the top-level type, the number and names of top-level keys, and the parse-error line/column when available, supports `--json` with sorted keys, and exits `0` for valid, `1` for invalid, `2` for bad arguments or missing/unreadable input.

## Tasks
1. `toml_check.py`: parse TOML with `tomllib` from files (binary) or stdin; report `top_level_type` (`table`), `top_level_key_count`, sorted `top_level_keys`, and `valid`.
2. `toml_check.py`: on `TOMLDecodeError` report `valid: false`, error message, and `line`/`column` extracted from the message when present (otherwise null); exit `1`.
3. `toml_check.py`: argparse CLI — positional files, `--json` flag; no files means stdin; missing/unreadable files and bad args exit `2`; `--json` output uses sorted keys.
4. `self_test.py` + `README.md`: direct-import self-test with runtime fixtures in a TemporaryDirectory inside this folder covering valid, nested, empty, invalid (line/column), stdin, `--json`, missing-file and bad-arg cases; README documents usage, exits, untested areas and the verification command.

## Done when
`cd tools/toml-check && python3 self_test.py` exits 0 and prints its pass line (record exact stdout/exit in a follow-up; not claimed from this writing step).
