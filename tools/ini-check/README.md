# ini-check

opportunity: none

Validate INI files using only the Python standard library (`configparser`).

## Usage

```sh
python3 ini_check.py file.ini
python3 ini_check.py --json file.ini
python3 ini_check.py < file.ini
python3 ini_check.py --json < file.ini
```

Human output reports source, valid yes/no, sections, section count, total
options count (sum of `parser.options(section)` across sections), and errors.
JSON output is a single object with sorted keys:
`errors`, `options_count`, `section_count`, `sections`, `source`, `valid`.

Parse errors are caught with a single generic `configparser.Error` handler
(falling back to `Exception`); `_error_message` adds a lowercase
`duplicate error:` or `missing section header:` prefix derived from the
exception text/class name at runtime, otherwise `parse error:`. No specific
configparser error subclass is named.

## Exit codes

- `0` — valid INI (at least one section, parses in strict mode)
- `1` — invalid INI: empty/no sections, missing section header, malformed
  line, duplicate section, or duplicate option
- `2` — bad arguments (argparse), or missing/unreadable input file

## Self-test

```sh
cd tools/ini-check && python3 self_test.py
```

The self-test imports `ini_check` directly, creates runtime fixtures in a
`TemporaryDirectory` inside this folder, checks valid/duplicate/missing/
empty cases, stdin, `--json` sorted keys and exit codes 0/1/2.

## Untested

- Interpolation syntax (disabled via `interpolation=None`), unusual encodings
  beyond UTF-8, very large files, and non-standard `configparser` extensions.
- Behaviour on Python versions other than the owner's interpreter.

## Verification

Not run in the writing step: no stdout, exit code or pass is claimed here.
Left for owner: run `cd tools/ini-check && python3 self_test.py` alone and
record its exact stdout/exit in README/ARTIFACTS.md.
