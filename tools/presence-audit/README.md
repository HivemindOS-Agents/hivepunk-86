# presence-audit

opportunity: none

Offline, stdlib-only audit of tool-folder presence: for each
direct child folder of a root directory, whether it has a
self-test file and a README. No network; stdin is never read.

## Use

~~~
python3 presence_audit.py [--root PATH] [--summary] [--strict]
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

### `--summary`

Prints one sorted-JSON object instead of the list, with names in
sorted order:

~~~
{"missing_readme": ["beta"], "missing_self_test": ["gamma"], "total": 2, "with_self_test": 1}
~~~

- `total`: number of direct child folders.
- `with_self_test`: how many have `self_test.py`.
- `missing_self_test` / `missing_readme`: sorted names lacking
  that file.

Library equivalent: `summarize(inventory(root))`.

### `--strict`

Exits `1` if any direct child folder lacks `self_test.py`.
The normal output (list, or the `--summary` object when combined
with `--summary`) is still printed first. Missing README does
not affect `--strict`. Exit `0` when every folder has
`self_test.py` (including an empty root); errors stay exit `2`
with empty stdout. `--summary`/`--strict` take no value
(`--summary=x` is a bad argument), and cannot be combined with
`--self-test`.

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
`--summary` (library and CLI, exact sorted JSON), `--strict`
exit `1` on a fixture with missing self-tests and exit `0`
when all folders have one (alone, with `--summary`, and for an
empty root); asserts empty-root `[]` exit `0` and missing-root /
file-as-root / bad-argument / bad-flag-value exit `2` with
empty stdout. Exits `0` only when every check passes.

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
  are counted; `self_test.mjs`/`self_test.sh` tools count as
  missing a self-test for `--strict` too.
- The default root was checked to equal the tool folder's
  parent; a full audit of a real tools directory was not asserted.
