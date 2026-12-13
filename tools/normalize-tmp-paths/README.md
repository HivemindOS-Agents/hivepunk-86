# normalize-tmp-paths

opportunity: none

Normalise per-run temp paths in text or files to `<tmp>`, as a
standalone CLI/library in the selftest-normalizer family.
`tools/selftest-normalizer/` is closed for its own work, so this
extension lives in its own folder and that folder was not touched.

## What it does

`normalize(text, roots=None)`:

1. Replaces every root candidate (explicit `roots` plus
   `tempfile.gettempdir()`) in both its `os.path.abspath()` and
   `os.path.realpath()` forms, at path boundaries only, so
   symlinked temp layouts (e.g. `/tmp` -> `/private/tmp`, a
   symlinked `$TMPDIR`) normalise whichever spelling appears,
   without corrupting `<tmp>/tmp<random>` or `/private/tmp/...`.
2. Consumes generic per-run prefixes — `/tmp/tmp*`,
   `/private/tmp/tmp*`, `/var/tmp/tmp*`, macOS
   `/var/folders/.../T/tmp*` (any number of segments between
   `folders/` and `/T/`), and Windows-style `...\\Temp\\tmp*`
   (also bare `Temp\\tmp*`).
3. Collapses a leftover `<tmp>/tmp<random>/...` segment and
   re-applies the generic patterns. Idempotent.

## Use

~~~
python3 normalize_tmp_paths.py [--check] [--write] [--json] [--root PATH]... [FILE...]
cat log.txt | python3 normalize_tmp_paths.py --root /some/root
~~~

- No FILE: stdin normalised to stdout.
- FILEs: normalised contents printed concatenated.
- `--write`: rewrite FILEs in place (needs at least one file).
- `--check`: write/print nothing (unless `--json`); exit 1 if any
  input would change, 0 if already normalised.
- `--json`: one line `{checked,written,changed,files}`; exit codes
  unchanged. Bad args/missing file/non-regular file: exit 2,
  empty stdout, error on stderr.
- Exit codes: 0 ok/unchanged, 1 would-change under `--check`,
  2 bad args/missing file.

Library: `normalize(text, roots=None)`, `parse(argv)`.

## Self-test

`python3 self_test.py` alone in this folder (stdlib/temp/symlink
fixtures, sockets blocked). Covers POSIX/macOS/Windows generic
prefixes, realpath expansion via a symlinked temp root (both
spellings), idempotence, after-root collapse, stdin and file CLI
in print/`--write`/`--check`/`--json` modes, and exit 2 cases.

## Untested

- Windows hosts: the `Temp\\tmp*` pattern is asserted as pure text
  normalisation on a POSIX host; not exercised on Windows.
- macOS hosts and non-tempdir symlinked layouts beyond the created
  symlink fixture.
- Binary/non-UTF-8 input, `--root` with a Windows-style path on a
  POSIX host beyond the separator-swap attempt, stdin with `--write`
  (rejected, exit 2).
- Paths merely looking like `tmp*` temp paths will also be
  normalised (accepted trade-off).
- Not run from the writing step; host/owner confirms with
  `cd tools/normalize-tmp-paths && python3 self_test.py`.
