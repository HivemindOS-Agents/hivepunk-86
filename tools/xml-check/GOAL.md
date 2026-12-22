# xml-check — Goal

Checkable goal: `xml_check.py` validates XML files (and stdin) using only the Python standard library, reports root tag and element/attribute counts for valid documents and line/column for parse errors, supports `--json` with sorted keys, and exits 0 (valid), 1 (invalid), or 2 (bad args / missing / unreadable). `self_test.py` run as `python3 self_test.py` in this folder passes all its checks.

Tasks:
1. Implement `xml_check.py` (stdlib only, `xml.etree.ElementTree`) with file and stdin input, counts, error position, `--json` sorted keys, and exits 0/1/2.
2. Implement `self_test.py` importing `xml_check` directly, with runtime fixtures in a TemporaryDirectory inside this folder, no socket and no `sys.path` manipulation, covering valid, invalid, stdin, JSON, and exit-code cases.
3. Write `README.md` with usage, exit codes, untested areas, and verification instructions (exact stdout/exit recorded only after a run).
4. Run `cd tools/xml-check && python3 self_test.py` alone and record its exact stdout/exit; claim no pass without that output.
