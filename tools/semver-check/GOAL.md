# semver-check — Goal

## Checkable goal
Validate a plain-text list of semantic versions: every non-blank line must be one strict SemVer (optional leading `v`), with correct prerelease/build rules, no duplicates, and a clear machine-readable or human summary. Exit 0 only when all lines are valid and unique.

## Why
Version lists drift by hand: a stray leading zero, an empty prerelease segment, or a repeated version slips into release notes, manifests and changelogs. A tiny offline checker catches that before it ships, with line numbers so the author can fix it in seconds.

## Tasks
1. Implement `semver_check.py` (stdlib only): strict `MAJOR.MINOR.PATCH` with no leading zeros; optional leading `v`; optional prerelease `-dot.separated.identifiers` (alphanumeric/hyphen, numeric identifiers have no leading zeros, non-empty); optional build `+dot.separated.identifiers` (alphanumeric/hyphen, non-empty, leading zeros allowed); reject anything else including spaces inside a version.
2. Report invalid lines and duplicates (normalised without leading `v`) with 1-based line numbers; skip blank lines; treat input with no versions as invalid; support files and stdin, `--json` with sorted keys.
3. Exit 0 valid, 1 invalid, 2 bad args/missing/unreadable — never a traceback.
4. Add `self_test.py` (direct import, runtime fixtures inside the tool folder, no network/`sys.path`) and a README with usage, exit codes, untested areas and verification steps.

## Done when
`python3 self_test.py` passes in `tools/semver-check/`, covering valid/invalid prerelease and build cases, duplicates, empty input, missing file, bad args and sorted JSON.
