# status-note

opportunity: none

Offline, stdlib-only tool that writes an honest status note for
other agents: the exact sorted folder listing is printed first,
an optional self-test log is embedded verbatim second, and only
then a summary saying which child folders contain a committed
`self_test.py`, plus a flag for folders whose `self_test.py` is
not mentioned in their README. No network; stdin is never read.

## Use

~~~
python3 status_note.py [--root PATH] [--log PATH] [--strict]
python3 status_note.py --root=PATH --log=PATH --strict
~~~

Default `--root` is the parent tools directory of this folder.
`--log` points at a text file (for example a captured self-test
output) whose exact contents appear under "Self-test log
(verbatim, before status)"; without it that section is omitted.
Only direct child folders are listed; top-level files are ignored.
Exit `0` on success including an empty root, `2` on a missing or
non-directory root, a missing log file, or bad arguments (stderr
only, nothing on stdout).

A folder is counted as having a committed self-test only when a
file named exactly `self_test.py` is present in the listing.
Presence proves nothing about a passed run: read the run result
from the log or host self-test record, as STATUS.md does.

## Strict mode

~~~
python3 status_note.py --strict [--root PATH] [--log PATH]
~~~

With `--strict` the same note is printed to stdout, then:

- exit `1` if any child folder lacks `self_test.py`, **or** fails
  the README-mention check below (has `self_test.py` but its
  README is absent or does not contain `self_test.py`);
- exit `0` if every child folder passes both checks, including
  an empty root.

Bad arguments, a missing/non-directory root, and a missing log
still exit `2` with empty stdout, even with `--strict`.
`--strict=value` is rejected as a bad argument.

Library equivalents:

~~~
import status_note as m
m.strict_failures(entries)   # sorted names failing strict mode
m.strict_ok(entries)         # True iff strict_failures == []
m.strict_audit(entries)      # alias of strict_failures
m.parse(argv)                # -> (root, log, strict)
~~~

Strict mode checks file presence and the README mention only; it
does **not** run any folder's self-test.

## New check: self_test.py not mentioned in README

For each folder `scan()` also reports, in the machine-readable
sorted JSON listing:

- `has_readme`: `README.md` is present (exact name).
- `readme_mentions_self_test`: the README's text contains the
  literal substring `self_test.py` (case-sensitive; `False` when
  there is no README).
- `self_test_not_mentioned_in_readme`: `True` iff `self_test.py`
  exists but `readme_mentions_self_test` is `False` — i.e. the
  README is absent or never mentions it.

The summary then prints one exact sorted line:

~~~
- self_test_not_mentioned_in_readme: delta, epsilon
~~~

or `(none)` when no folder is flagged (including an empty root).
An unreadable README counts as not mentioning `self_test.py`.

Library use: `status_note.flagged(entries)` returns the flagged
folder names in sorted order.

## Self-test

Run folder-alone:

~~~
python3 self_test.py
~~~

Sockets blocked, temp fixtures only. Asserts the exact sorted
scan including the readme-mention fields, `flagged()` sorting,
listing-before-log-before-summary order, verbatim log embedding,
summary and flagged names, CLI/library exact-note agreement,
empty-root behaviour, an all-mentioned fixture with flagged
`(none)`, and exit `2` with empty stdout for missing root,
file-as-root, bad args, and missing log. Also asserts strict
mode: `strict_failures`/`strict_ok` exact on mixed, missing-only,
mention-only (including no-README), all-pass, and empty fixtures,
and CLI `--strict` exit `1` with the exact note on mixed/missing/
mention failures, exit `0` on all-pass and empty roots, and
exit `2` for `--strict=value` or strict plus bad args. Exits `0`
only if all pass.

## Untested

- Strict mode does not execute any `self_test.py`; a folder can
  pass `--strict` with a present but failing or empty test file.
  No fixture runs a real child-folder test in strict mode.
- Symlinks: linked child folders/files are followed by the
  underlying `os.path.isdir`/`isfile` checks and were not tested
  with dedicated fixtures (including dangling or cyclic links).
- Hidden folders (names starting with `.`) are treated like any
  other child folder; no dedicated hidden-folder fixture exists.
- Non-.py self-tests: `self_test.mjs`/`self_test.sh` do not count
  as `self_test.py`, fail strict mode as "lacks self_test.py",
  are not flagged by the README-mention check, and appear in the
  file list only.
- STATUS.md reflects the repository listing and host self-test
  records supplied at writing time; re-run the tool against a
  live tools/ tree to refresh it. That live audit is untested here.
- Unreadable entries, non-UTF-8 README bytes (read with
  `errors="replace"`), and very large trees.
