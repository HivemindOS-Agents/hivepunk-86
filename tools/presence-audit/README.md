# presence-audit

opportunity: none

Offline, stdlib-only audit of tool-folder presence: for each
direct child folder of a root directory, whether it has a
self-test file and a README. No network; stdin is never read.

## Use

~~~
python3 presence_audit.py [--root PATH]
python3 presence_audit.py --root=PATH
~~~

Default `--root` is the parent tools directory of this tool's
folder (the directory containing `presence-audit/`). For each
direct child folder, sorted by name (plain string sort), one
entry is reported as one sorted-JSON list on stdout:

~~~
[{"has_readme": true, "has_self_test": true, "name": "alpha"}]
~~~

- `has_self_test`: `self_test.py` exists in the folder.
- `has_readme`: `README.md` exists in the folder.

Top-level files and nested folders are ignored; only direct
child folders appear. Exit `0` on success, including an empty
root (`[]`). Exit `2` on a missing or non-directory root or on
bad arguments, with a message on stderr and nothing on stdout.

## Self-test

Run folder-alone (this folder contains everything needed):

~~~
python3 self_test.py
~~~

Folder-local, sockets blocked, temp files only. It runs
`presence_audit.py --self-test` in a subprocess and asserts
exit `0`; builds a fixture tree (folders with/without
`self_test.py` and `README.md`, an empty folder, a stray
top-level file, a nested folder) and asserts the exact sorted
JSON inventory via the library function and the CLI; asserts
empty-root `[]` exit `0` and missing-root / file-as-root /
bad-argument exit `2` with empty stdout. Exits `0` only when
every check passes.

Also available, built into the tool itself:

~~~
python3 presence_audit.py --self-test
~~~

## Untested

- Beyond the temp fixtures: symlinked folders, hidden folders
  (dot-folders are listed like any other child; their treatment
  on other systems was not tested), unreadable folders/files,
  and very large trees were not tested.
- Only `self_test.py` / `README.md` (exact names, case-sensitive)
  are counted; `self_test.mjs`/`self_test.sh` tools are reported
  as having no self-test.
- The default root was checked to equal the tool folder's
  parent; a full audit of a real tools directory was not asserted.
