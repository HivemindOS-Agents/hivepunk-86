# tsv-check — Goal

## Checkable goal

A stdlib-only Python tool `tsv_check.py` in this folder validates TSV files or stdin: it reports whether the input is valid TSV (tab-separated fields, consistent column count per row, no blank lines, quoting not special), emits human-readable or `--json` output with sorted keys, and exits 0 for valid, 1 for invalid, and 2 for bad arguments or a missing/unreadable input.

## Tasks

1. Implement `validate_text(text, source)` in `tsv_check.py`: split each line on tab only (quotes are ordinary characters), set the expected column count from the first non-blank row, flag every later row with a different field count with its 1-based line number, flag every blank line (an empty line, including a trailing blank line; a final newline alone is not a blank line), and flag empty input as invalid. Return a dict with `ok`, `source`, `rows` (non-blank rows counted), `columns` (expected count, 0 if none) and `errors` (list of `line`/`message`).
2. Implement `main(argv=None)`: one optional file argument (otherwise read stdin), `--json` flag printing `json.dumps(result, sort_keys=True, indent=2)`; human output prints `OK: <source>: <rows> rows, <columns> columns` or `INVALID: <source>: <n> error(s)` plus one `line X: message` per error. Convert argparse `SystemExit` (bad args -> 2, `--help` -> 0) and file-read `OSError`/`UnicodeError` (missing/unreadable -> 2, message to stderr) into clean return codes with no traceback. Return 0 if valid, 1 if invalid, 2 on bad args/missing/unreadable.
3. Add `self_test.py` importing `tsv_check` directly (no `sys.path`, no socket, no extra packages), creating fixtures at runtime in a `TemporaryDirectory` inside this folder, and asserting: a valid 3-column file, consistent-count logic, blank-line and empty-input errors, quoting-not-special (a quoted tab still splits and breaks the count), `--json` sorted-key content, exit codes 0/1/2 via `main()` including bad args and a missing file, and exact error line numbers. It prints a final pass line and exits 0 only when every check passes.
4. Document usage, semantics, exit codes, untested areas and verification in `README.md`, using `~~~` fences.

## Done when

`python3 self_test.py` run alone in this folder exits 0; exit codes 0/1/2 are each exercised; `--json` output parses and has sorted keys; no non-stdlib or non-allowlisted module is imported.
