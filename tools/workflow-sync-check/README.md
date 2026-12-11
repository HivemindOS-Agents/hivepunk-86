# workflow-sync-check

Verifies (and optionally syncs) the deployed copy of the
presence-audit GitHub Actions workflow against the validated
workflow embedded in `workflow_sync_check.py`, byte-for-byte.
Stdlib only, no network, stdin never read.

Note: `tools/status-note/` is closed for its own work per
progress; this step changed only this folder.

## Use

~~~
python3 workflow_sync_check.py [--source PATH] [--dest PATH] [--sync] [--json] [--quiet] [--diff]
~~~

Defaults (derived from this file's location):
- source = `<repo>/tools/presence-audit/presence-audit.yml`
- dest = `<repo>/.github/workflows/presence-audit.yml`

- Plain mode: prints `source=... dest=... embedded_valid=...`
  (each side `match`/`mismatch`/`missing`). Exit `0` only if
  both match the embedded workflow and it is structurally
  valid; exit `1` on missing/mismatch; exit `2` on bad args
  or unreadable explicit paths, with empty stdout.
- `--sync`: writes dest from source only when source is
  byte-identical to the embedded workflow. Refusal (missing
  or tampered source) exits `1` with nothing on stdout and
  does not create dest.
- `--json`: plain-check stdout becomes one JSON object with
  `source`, `dest`, `embedded_valid`, `ok`, `source_path`,
  `dest_path`; successful `--sync` stdout becomes a JSON
  object with `synced: true`. Exit codes unchanged. Sync
  refusal still prints nothing to stdout (message on stderr),
  even with `--json`. Bad args still exit `2` with empty
  stdout. `--json` takes no value (`--json=x` is a bad arg).
- `--quiet`: suppresses stdout on success only (plain,
  `--json`, and successful `--sync`), exit `0`. Failures
  still print their normal plain/JSON output and exit `1`,
  except sync refusal which still prints nothing to stdout.
  `--quiet` takes no value (`--quiet=x` exits `2`). Bad args
  still exit `2` with empty stdout.
- `--diff`: on a plain check where both files exist and
  differ, also prints a unified diff (`--- source`,
  `+++ dest`, `-`/`+` lines) of source vs dest after the
  normal output, exit `1` as usual. On match there is no
  diff content and normal output/exit `0` are unchanged.
  A missing side produces no diff (normal `missing` output,
  exit `1`). With `--json` the payload gains a `diff` field:
  the diff text on mismatch, `""` on match/missing. With
  `--quiet`, success is still silent; failures still print
  normal output plus the diff. With `--sync`, a successful
  sync emits no diff (plain: normal line; JSON: `diff: ""`
  if `--diff` given); sync refusal still exits `1` with
  empty stdout even with `--diff`. `--diff` takes no value
  (`--diff=x` exits `2` with empty stdout).

Examples:

~~~
python3 tools/workflow-sync-check/workflow_sync_check.py
python3 tools/workflow-sync-check/workflow_sync_check.py --json
python3 tools/workflow-sync-check/workflow_sync_check.py --sync --json
python3 tools/workflow-sync-check/workflow_sync_check.py --quiet
python3 tools/workflow-sync-check/workflow_sync_check.py --diff
python3 tools/workflow-sync-check/workflow_sync_check.py --diff --json
~~~

Library: `WORKFLOW`, `repo_root()`, `default_paths(root)`,
`check_texts(source, dest, embedded)`,
`check_files(source, dest, embedded)`,
`unified_diff_text(source_text, dest_text, source_path, dest_path)`,
`sync(source, dest, embedded)`,
`parse(argv) -> (source, dest, do_sync, as_json, quiet, do_diff)`, `main(argv)`.

## Self-test

Run folder-alone: `python3 self_test.py` (sockets blocked,
temp fixtures only). Covers embedded validity, match/
mismatch/missing, sync creation and refusal (plain,
`--json`, `--quiet`, and `--diff` combinations), CLI exit
codes, JSON parsing for match/missing/mismatch, quiet
success silence and quiet failure output, `--diff` output
on mismatch (plain/JSON/quiet, library `unified_diff_text`)
and its absence on match/missing/successful sync, and
bad-args exit `2` with empty stdout (including `--json=x`,
`--quiet=x`, `--diff=x`).
Exits `0` only if all checks pass.

## Untested

- Whether `<repo>/.github/workflows/presence-audit.yml` is
  actually committed in the repository root: this tool can
  check/sync it locally, but that copy was not confirmed
  from the writing step.
- Whether GitHub Actions actually runs the workflow on
  push/PR; that needs a real CI run, not this local check.
- YAML semantics beyond the embedded structural checks
  (tabs/final-newline/key strings); no YAML parser is used.
  The `--diff` output is a text unified diff only; its
  rendering for binary/non-UTF-8 files is not handled
  (unreadable files exit `2` via `OSError`/`UnicodeDecodeError`).
- Symlinks, permissions errors on dest parent beyond
  `OSError` -> exit `2`, and concurrent modification during
  sync are untested.
- No passing host output is claimed from the writing step;
  the folder-alone host run after commit is the confirming
  check.
