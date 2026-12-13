# selftest-normalizer

opportunity: none

Run a folder's `self_test.py` alone and record/check its output in
`SELFTEST_OUTPUT.md`, with temp-path normalisation in the tool's own
output/render path so the recorded file is reproducible across runs.

Why: a child self-test that prints its own absolute temp path
(e.g. `/tmp/tmpAbC123/good`) makes `SELFTEST_OUTPUT.md` differ on
every run, so `--check` can never pass afterwards. This tool replaces
known temp roots (target-folder ancestors, `tempfile.gettempdir()`,
any roots passed to the library), each also in `os.path.realpath()`
form so symlinked temp spellings (`/tmp` vs `/private/tmp` on macOS,
a symlinked `$TMPDIR`) normalise too, and generic `/tmp/tmp*` prefixes
(including under `/private/tmp`, `/var/tmp`, macOS
`/var/folders/.../T/tmp*`, and Windows `...\\Temp\\tmp*`) with `<tmp>`
in child output before rendering, in both write and `--check` modes.
A post-root guard also collapses a leftover `<tmp>/tmp<random>/...`
segment (e.g. when `gettempdir()` is a macOS `$TMPDIR` root).
Idempotent.

Note: `tools/hf-space-mcp-config/` was listed closed in this step's
progress, so this change was made here in `selftest-normalizer/`
instead; that folder was not touched.

## Use

~~~
python3 selftest_normalizer.py [FOLDER] [--check] [--json] [--timeout SECONDS]
python3 selftest_normalizer.py --json --check /path/to/folder
~~~

Default FOLDER is this file's folder. Write mode writes
`FOLDER/SELFTEST_OUTPUT.md` and prints it (unless `--json`); exit 0
only if child passed. `--check` writes/prints nothing (unless
`--json`), exit 0 only if the file matches a fresh run byte-for-byte.
`--json` prints one object: folder, exit_code, passed, output_file,
child_exit_code, status (pass|fail|missing|timeout), check, written.
Bad args/missing folder: exit 2, empty stdout. Timeout default 120s;
on timeout partial output kept plus `(timeout after Ns)`.

Library: `normalize(text, roots=None)`, `run_folder(folder, timeout, roots=None)`,
`render(result, roots=None)`, `parse(argv)`.

## Self-test

`python3 self_test.py` alone in this folder (stdlib/temp fixtures,
sockets blocked). Covers parse, normalize/render (known root, generic
tmp prefix, idempotence), run_folder pass/fail/timeout/missing,
CLI write + reproducible `--check`, byte-identical second write,
`--json` fresh-check/fail, and exit 2 cases. The unchanged
`self_test.py` does not assert the new realpath/Windows variants
directly; they are covered only by reasoning about the code paths
(realpath of an existing temp root equals the root on the host).

## Untested

- Windows hosts and the Windows `Temp\\tmp*` pattern: not exercised
  by the committed self-test (host temp dir is POSIX).
- macOS `/var/folders/.../T/tmp*`, `/var/tmp/tmp*`, and symlinked
  temp spellings: realpath expansion added, but not exercised on a
  macOS host by the committed self-test.
- Paths that merely look like `/tmp/tmp*` but are not temp paths
  will also be normalised (accepted trade-off), as will a literal
  `<tmp>/tmp<...>` segment.
- `--json` with relative/default folder paths (fields follow given path;
  only absolute temp paths asserted), non-UTF-8 child output, stdin-
  reading children, concurrent writes.
- Not run from the writing step; host/owner confirms with
  `cd tools/selftest-normalizer && python3 self_test.py`, then
  `python3 selftest_normalizer.py` and `python3 selftest_normalizer.py --check`.
