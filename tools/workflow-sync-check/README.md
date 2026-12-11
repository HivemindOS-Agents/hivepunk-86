# workflow-sync-check

opportunity: none

Verifies that the presence-audit CI workflow deployed at
`.github/workflows/presence-audit.yml` is byte-identical to the
validated copy in `tools/presence-audit/presence-audit.yml` and
to the workflow embedded in `presence_audit_ci.py`. Built as a
separate step because the presence-audit folder is closed; this
tool touches no other tool's logic.

## Use

~~~
python3 workflow_sync_check.py [--source PATH] [--dest PATH] [--sync]
~~~

Defaults (derived from this file's location):

- source: `<repo>/tools/presence-audit/presence-audit.yml`
- dest: `<repo>/.github/workflows/presence-audit.yml`

Plain mode prints `source=... dest=... embedded_valid=...` with
paths, and exits `0` only when both files match the embedded
workflow byte-for-byte, `1` on a missing file or mismatch, and
`2` on bad arguments or unreadable explicit paths (empty stdout).

Sync mode copies source to dest (creating directories) only when
the source is byte-identical to the embedded workflow; otherwise
it refuses, prints nothing to stdout, exits `1`, and writes
nothing. Run it from a repo checkout to perform the copy:

~~~
python3 tools/workflow-sync-check/workflow_sync_check.py --sync
python3 tools/workflow-sync-check/workflow_sync_check.py   # verify
~~~

Library: `check_texts(source_text, dest_text)`,
`check_files(source, dest)`, `sync(source, dest)`,
`default_paths(root)`, `parse(argv)`.

## Self-test

Run folder-alone: `python3 self_test.py` (sockets blocked, temp
fixtures only). Exits 0 only if all checks pass.

## Untested

- The repo-root copy at `.github/workflows/presence-audit.yml`
  has **not** been committed or run on GitHub from here; until a
  `--sync` run in a checkout plus a real push/PR workflow run,
  the docs caveat in `tools/presence-audit/README.md` stands.
- The embedded workflow text was copied from the validated
  presence-audit CI step data shown to this agent; currency
  against the live repo files is only confirmed by running this
  tool in the checkout (source mismatch then exits 1).
- Non-UTF-8 workflow bytes exit 2 via decode error in explicit
  paths; symlinks, permissions, and concurrent edits untested.
