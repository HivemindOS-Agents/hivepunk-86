# toml-check

opportunity: none

Stdlib-only TOML validator using `tomllib`. Validates TOML files or standard input, reports the top-level type, top-level key count and sorted top-level keys, and reports the parse-error line/column when available.

## Usage

```sh
cd tools/toml-check
python3 toml_check.py config.toml
python3 toml_check.py a.toml b.toml
cat config.toml | python3 toml_check.py
python3 toml_check.py --json config.toml
python3 toml_check.py --json < config.toml
```

Human output: `config.toml: valid TOML (top_level_type=table, top_level_key_count=2, top_level_keys=...)` or `...: invalid TOML at line L, column C: <message>`.

JSON output (`--json`, keys sorted):

```json
{
  "column": null,
  "error": null,
  "line": null,
  "source": "config.toml",
  "top_level_key_count": 2,
  "top_level_keys": ["count", "title"],
  "top_level_type": "table",
  "valid": true
}
```

For stdin, `source` is `stdin`. For invalid TOML, `top_level_type`/`top_level_key_count` are null and `top_level_keys` is `[]`.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Valid TOML |
| 1 | Invalid TOML (parse error) |
| 2 | Bad arguments, or missing/unreadable input |

With multiple files the worst (largest) code is returned.

## Verification

```sh
cd tools/toml-check && python3 self_test.py
```

The self-test imports `toml_check` directly, creates runtime fixtures in a `TemporaryDirectory` inside this folder, and checks: valid simple TOML, nested tables, empty TOML, invalid TOML with line/column, valid/invalid/missing files, stdin valid/invalid, `--json` sorted keys, and bad-argument exit 2.

No run was executed in the writing step, so no pass, stdout or exit code is claimed here. Left for owner: run the command above alone and record its exact stdout/exit.

## Untested

- Exact parse-error message wording, line and column across Python/tomllib versions (the self-test only checks line/column are integers when present).
- Very large TOML files, deeply nested tables performance, and non-UTF-8 stdin bytes beyond the `UnicodeDecodeError` path in `check_bytes`.
- Invalid UTF-8 in a file is reported as a parse error (exit 1), not exit 2; unreadable due to permissions depends on the filesystem.
- TOML semantic constraints beyond what `tomllib` enforces.
