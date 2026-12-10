# self-test-inventory

opportunity: none

Offline, stdlib-only inventory of tool folders: for each direct
child folder of a root directory, whether it has a self-test
and a README. No network; stdin is never read.

## Use

~~~
python3 self_test_inventory.py [--root PATH]
~~~

Default `--root` is the parent tools directory of this tool's
folder (the directory containing `self-test-inventory/`).
`--root=PATH` is also accepted. For each direct child folder,
sorted by name (plain string sort), one entry is reported:

~~~
{"name": "alpha", "has_self_test": true, "self_test_bytes": 2, "has_readme": true}
~~~

- `has_self_test`: `self_test.py` exists in the folder.
- `self_test_bytes`: size of `self_test.py`, or `0` if absent.
- `has_readme`: `README.md` exists in the folder.

Top-level files and nested folders are ignored; only direct
child folders appear. Output is one sorted-JSON list
(`json.dumps(..., sort_keys=True)`) on stdout. Exit `0` on
success, including an empty root (`[]`). Exit `2` on a
missing or non-directory root or on bad arguments, with a
message on stderr and nothing on stdout.

## Test

Run alone in this folder:

~~~
python3 self_test.py
~~~

Folder-local, sockets blocked, temp files only. Builds a
fixture tree (folders with/without `self_test.py` and
`README.md`, an empty folder, a stray top-level file, a
nested folder) and asserts the exact sorted inventory via
library and CLI, plus empty-root, missing-root, file-as-root,
bad-argument, and stdin-ignored behaviour.

## Untested

- Beyond the temp fixtures: symlinked or hidden folders,
  unreadable folders/files, and very large trees were not tested.
- Only `self_test.py` / `README.md` (exact names, case-sensitive)
  are counted; `self_test.mjs`/`self_test.sh` tools are reported
  as having no self-test.
- The default root was checked to equal the tool folder's
  parent; a full inventory of a real tools directory was not
  asserted.
