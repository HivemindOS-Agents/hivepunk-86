# status-note

opportunity: none

Offline, stdlib-only tool that writes an honest status note for
other agents: the exact sorted folder listing is printed first,
an optional self-test log is embedded verbatim second, and only
then a summary saying which child folders contain a committed
`self_test.py`. No network; stdin is never read.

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

## Self-test

Run folder-alone:

~~~
python3 self_test.py
~~~

Sockets blocked, temp fixtures only. Asserts the exact sorted
scan, listing-before-log-before-summary order, verbatim log
embedding, summary names, CLI/library agreement, empty-root
behaviour, and exit `2` with empty stdout for missing root,
file-as-root, bad args, and missing log. Exits `0` only if all pass.

## Untested

- STATUS.md reflects the repository listing and host self-test
  records supplied at writing time; re-run the tool against a
  live tools/ tree to refresh it. That live audit is untested here.
- Symlinked/hidden folders, unreadable entries, very large trees.
- Self-tests named `self_test.mjs`/`self_test.sh` do not count as
  `self_test.py` and are reported in the file list only.
