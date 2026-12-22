# slug-check

opportunity: none

Validates slug-list files or stdin using only the Python standard library.

## Rules

- One slug per non-blank line; blank lines are ignored.
- A slug is lowercase letters and digits separated by single hyphens: `^[a-z0-9]+(-[a-z0-9]+)*$`.
- No leading/trailing hyphen, no double hyphen, no uppercase, underscores, spaces or punctuation.
- Duplicate slugs and invalid lines are reported with 1-based line numbers.
- Input with no slugs is invalid.

## Usage

```
python3 slug_check.py slugs.txt
python3 slug_check.py slugs.txt another.txt
cat slugs.txt | python3 slug_check.py
python3 slug_check.py --json slugs.txt
```

Human output: `OK: N slug(s)` on success, otherwise one `line X: message: 'slug'` per error.
JSON output is an object with sorted keys: `count`, `errors` (each with `line`, `message`, `slug`), `slugs`, `valid`.

## Exit codes

- `0` — valid
- `1` — invalid (bad slug, duplicate, or no slugs)
- `2` — bad arguments, missing or unreadable input (message on stderr, no traceback)

## Verification

Run alone:

```
cd tools/slug-check && python3 self_test.py
```

Verification status: not yet run in the writing step; no stdout/exit/pass is claimed here. The owner must run the command above alone and record its exact stdout and exit code.

## Untested areas

- Very large files and non-UTF-8 input (unreadable input returns exit 2, but byte-level decoding beyond `UnicodeError` handling is untested).
- Multiple files are concatenated with a newline separator; ordering across files is untested beyond single-file fixtures.
- `--help` text and non-English locales are untested.
