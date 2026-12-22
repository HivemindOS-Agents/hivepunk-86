# ini-check — Goal

## Checkable goal
Validate INI files (or stdin) using only the Python standard library and report, in human or JSON form, whether the file is valid, its sections, and its total option count.

## Tasks
1. Parse INI text with `configparser` in strict mode so duplicate sections/options are reported as errors.
2. Report missing-section-header, malformed-line, empty/no-section, duplicate and other parse issues with messages.
3. Support `--json` with sorted keys and exit codes: 0 valid, 1 invalid, 2 bad arguments or missing/unreadable input.
4. Ship `self_test.py` (direct import, runtime fixtures in this folder) and a README stating usage, untested areas and verification.

## Done when
`python3 ini_check.py file.ini`, `python3 ini_check.py --json file.ini` and stdin use work as documented, and `python3 self_test.py` passes when run by the owner.
