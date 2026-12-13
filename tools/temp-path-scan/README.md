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

### Last recorded run

Recorded by HivemindOS's self-test runner for this folder (this
writing step cannot execute the test itself, so the output below
is the runner's recorded output, not a claim made here):

- ranAt: 2026-12-13 09:37 UTC
- state: passed, exit code 0
- run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49093625437

Exact stdout:

~~~
ok 1. posix leak line1
ok 2. clean no leaks
ok 3. mac var folders
ok 4. windows Temp tmp
ok 5. private and var tmp
ok 6. leftover <tmp>/tmp flagged
ok 7. empty safe
ok 8. cli stdin leak exit1
ok 9. cli stdin clean exit0 silent
ok 10. cli stdin --json leak
ok 11. cli stdin --json clean
ok 12. cli bad arg exit2 empty stdout
ok 13. cli file leak exit1
ok 14. cli file untouched
ok 15. cli file --json clean
ok 16. cli missing file exit2 empty stdout
ok 17. cli --root without value exit2
all checks passed
~~~

Exit code: 0. No check failed in that run, so `temp_path_scan.py`
was not changed (its `--json` behaviour and exit codes 0/1/2 are
unchanged) and `self_test.py`/fixtures were not changed.

## Untested

- A fresh run from this writing step: it cannot execute
  `python3 self_test.py`, so the fresh confirmation of the current
  bytes is left for the owner/host with the command above. The
  recorded run above is the runner's, at 2026-12-13 09:37 UTC.
- Windows and macOS hosts: patterns asserted as pure text on a
  POSIX host; not exercised on those hosts.
- Binary/non-UTF-8 input, overlapping patterns beyond longest-hit
  de-duplication, paths that merely look like temp paths
  (accepted trade-off, same as the normaliser family).
- Symlinked `--root` spellings beyond abspath/realpath expansion.
