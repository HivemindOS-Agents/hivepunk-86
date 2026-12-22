# json-check

opportunity: none

Validate JSON files or stdin and report, per input, whether it is
valid, its top-level kind and Python type, and — when invalid — the
parse-error position (line, column, character offset).

## Usage

~~~sh
cd tools/json-check
python3 json_check.py data.json
python3 json_check.py a.json b.json
python3 json_check.py --json data.json
printf '{"a": 1}' | python3 json_check.py
printf '[1,' | python3 json_check.py --json
~~~

With no file argument the JSON text is read from stdin.

Human output, one line per input:

~~~text
data.json: valid (object, dict)
bad.json: invalid at line 1 column 6 (pos 5): Expecting ',' delimiter
~~~

`--json` prints a single JSON object with sorted keys, e.g.
`{"count": 1, "exit_code": 0, "results": [...], "valid": true}`.
Each result has `source`, `status` (`valid`/`invalid`/`missing`/
`unreadable`), `valid`, `top_level_kind` (object/array/string/number/
boolean/null, or `invalid`), `python_type`, `char_count`, and `error`
(`null` when valid, otherwise `kind`, `message`, `line`, `column`,
`pos`).

## Exit codes

| Code | Meaning |
|---|---|
| 0 | every input is valid JSON |
| 1 | at least one input is invalid JSON (bad syntax / non-UTF-8) |
| 2 | bad arguments, or a file is missing/unreadable (takes precedence over 1) |

## Verification

~~~sh
cd tools/json-check && python3 self_test.py
~~~

The self-test imports `json_check` directly (no socket, no sys.path
manipulation), builds fixtures at run time in a TemporaryDirectory
inside this folder, and checks valid kinds/types, error positions,
`--json` sorted-key output, and the 0/1/2 exit codes including bad
arguments. No run was executed in the step that wrote this tool, so
no pass or exact stdout/exit is claimed here; the owner runs the
command above alone and records its exact stdout and exit code.

## Untested / not covered

- Very large files (whole file is read into memory).
- Duplicate object keys (accepted, last value wins, per `json`).
- Non-UTF-8 files are reported as invalid JSON with a byte offset,
  not line/column.
- Directories as arguments count as unreadable (exit 2).
- JSON5/JSONC comments or trailing commas are invalid, by design.
