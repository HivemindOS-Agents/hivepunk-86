# semver-check

opportunity: none

Validate a plain-text list of semantic versions, one per non-blank line, from files or standard input. Stdlib only, offline.

## Rules

- Each non-blank line is one strict SemVer: `MAJOR.MINOR.PATCH`.
- Optional leading `v` (or `V`) is allowed and normalised away.
- MAJOR/MINOR/PATCH are non-negative integers with no leading zeros.
- Optional prerelease `-alpha.1.x`: dot-separated identifiers of `[0-9A-Za-z-]`; purely numeric identifiers must not have leading zeros; no empty identifiers.
- Optional build `+meta.001`: dot-separated identifiers of `[0-9A-Za-z-]`; no empty identifiers; leading zeros allowed.
- Duplicates are detected after normalising away the leading `v`, so `1.2.3` and `v1.2.3` collide.
- Blank lines are skipped. Input with no versions at all is invalid.
- Invalid and duplicate lines are reported with 1-based line numbers.

## Usage

~~~sh
python3 semver_check.py versions.txt
python3 semver_check.py a.txt b.txt
cat versions.txt | python3 semver_check.py
python3 semver_check.py --json versions.txt
~~~

Human output prints a summary for valid files and `line: type: content (reason)` lines to stderr for invalid input. `--json` prints a JSON object (sorted keys) per file with `count`, `errors`, `source`, `valid` and `versions`.

## Exit codes

- `0` — valid
- `1` — invalid (bad version, duplicate, or no versions)
- `2` — bad arguments, missing or unreadable file/input (clean message, no traceback)

## Verification

Run alone in this folder:

~~~sh
cd tools/semver-check && python3 self_test.py
~~~

Status: **not yet run in the writing step** — no exact stdout/exit was captured and no pass is claimed here .

Left for owner: run the command above alone and record its exact stdout/exit here.

## Untested

- Not run against real-world version files, very large lists, or non-UTF-8 input beyond the missing/unreadable error path.
- Stdin behaviour is exercised only through `validate_text`, not by piping into `main()` in the self-test.
- Build metadata is treated as part of a version's identity for duplicate detection, even though SemVer precedence ignores it.
