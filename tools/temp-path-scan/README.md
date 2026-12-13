# temp-path-scan

opportunity: none

Scan stdin or files for per-run temp-path leaks that make logs and
self-test output non-reproducible, before normalising them (see the
closed `normalize-tmp-paths` tool, which was not touched here).

## What it does

`scan_text(text, source, roots=None)` returns one entry per leak:
`{source, line, text}`. Patterns:

- `/tmp/tmp*`, `/private/tmp/tmp*`, `/var/tmp/tmp*`
- macOS `/var/folders/.../T/tmp*` (any number of segments)
- Windows `...\\Temp\\tmp*` (and bare `Temp\\tmp*`)
- leftover `<tmp>/tmp*` segments
- `<root>/tmp*` for `--root` values and `tempfile.gettempdir()`,
  in both abspath and realpath forms

## Use

~~~
python3 temp_path_scan.py [--json] [--root PATH]... [FILE...]
cat log.txt | python3 temp_path_scan.py
python3 temp_path_scan.py --json build.log
~~~

- No FILE: scan stdin. Default output: `SOURCE:LINE: MATCH` per leak.
- `--json`: one line `{checked,leaks,count,files}`
  (`checked` is true only for stdin).
- Exit codes: 0 no leaks, 1 leaks found, 2 bad args/missing file
  (empty stdout, error on stderr). Scan never modifies files.
- Library: `scan_text(text, source, roots=None)`, `parse(argv)`.

## Self-test

Run alone in this folder, exactly as the runner does:

~~~
cd tools/temp-path-scan && python3 self_test.py
~~~

Stdlib/temp fixtures only, sockets blocked. Covers POSIX/macOS/
Windows/leaked-`<tmp>` patterns, clean input, stdin and file CLI,
`--json` in leak and clean cases, and exit-2 cases.

## Untested

- Not run from the writing step that created it; no output is
  claimed here. Owner/host to confirm with the command above.
- Windows and macOS hosts: patterns asserted as pure text on a
  POSIX host; not exercised on those hosts.
- Binary/non-UTF-8 input, overlapping patterns beyond longest-hit
  de-duplication, paths that merely look like temp paths
  (accepted trade-off, same as the normaliser family).
- Symlinked `--root` spellings beyond abspath/realpath expansion.
