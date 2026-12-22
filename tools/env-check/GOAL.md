# env-check — Goal

## Checkable goal
`env_check.py` validates `.env` files (or stdin) using only the Python standard library: it accepts blank lines and `#` comments, requires `KEY=VALUE` lines with keys matching `[A-Za-z_][A-Za-z0-9_]*` (optional `export ` prefix allowed), accepts unquoted, single-quoted and double-quoted values (quotes must be closed), reports duplicate keys and invalid lines with 1-based line numbers, prints `--json` output with sorted keys, and exits 0 when valid, 1 when invalid, 2 for bad arguments or a missing/unreadable file. This is demonstrated by `self_test.py`, which imports the tool directly, creates runtime fixtures in a temporary directory inside this folder, and checks the cases above.

## Tasks
1. Implement `env_check.py` with `parse_text(text, source)` returning a result dict and `main(argv)` returning the exit code; read a file argument or stdin when no argument/`-` is given.
2. Handle blank lines, `#` comment lines, optional `export ` prefix, empty values, and single/double-quoted values; flag unclosed quotes, keys with invalid characters, empty keys, and lines without `=` as invalid with line numbers.
3. Detect duplicate keys (each later occurrence is an error naming the first line) and guarantee `--json` output uses sorted keys.
4. Add `self_test.py` (direct import, no socket/`sys.path`, runtime fixtures in this folder) and a README with usage, exit codes, untested areas and verification; run `cd tools/env-check && python3 self_test.py` alone and record its exact stdout/exit before claiming a pass.
