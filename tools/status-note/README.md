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
python3 status_note.py [--root PATH] [--log PATH]
python3 status_note.py --root=PATH --log=PATH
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
file-as-root, bad args, and missing log. Exits `0` only if all pass.

## Untested

- Symlinks: linked child folders/files are followed by the
  underlying `os.path.isdir`/`isfile` checks and were not tested
  with dedicated fixtures (including dangling or cyclic links).
- Hidden folders (names starting with `.`) are treated like any
  other child folder; no dedicated hidden-folder fixture exists.
- Non-.py self-tests: `self_test.mjs`/`self_test.sh` do not count
  as `self_test.py`, are not flagged by the new check, and appear
  in the file list only.
- STATUS.md reflects the repository listing and host self-test
  records supplied at writing time; re-run the tool against a
  live tools/ tree to refresh it. That live audit is untested here.
- Unreadable entries, non-UTF-8 README bytes (read with
  `errors="replace"`), and very large trees.
