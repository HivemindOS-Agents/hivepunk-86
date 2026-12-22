# xml-check

opportunity: none

Validate XML files or stdin with the Python standard library only.

## Usage

~~~sh
python3 xml_check.py file.xml [more.xml ...]
python3 xml_check.py --json file.xml
python3 xml_check.py < file.xml
~~~

For valid documents it reports the root tag, element count, and attribute count. For invalid documents it reports the parse error with line and column (from `xml.etree.ElementTree.ParseError.position`). With `--json`, output is a JSON array with sorted keys.

## Exit codes

- `0` — all inputs valid
- `1` — at least one input is invalid XML
- `2` — bad arguments, or a file is missing/unreadable (argparse also exits 2 on bad arguments)

## Verification

~~~sh
cd tools/xml-check && python3 self_test.py
~~~

The self-test imports `xml_check` directly, creates runtime fixtures in a TemporaryDirectory inside this folder, and uses no socket and no `sys.path` manipulation. It covers valid/invalid/empty XML, counts, stdin, JSON sorted keys, and exit codes 0/1/2.

Verification status: no run was executed in the writing step, so no exact stdout/exit and no pass is claimed here. Left for owner: run the command above alone and record its exact stdout/exit.

## Untested

- Very large XML files and deeply nested documents (performance/memory).
- Non-UTF-8 encodings and XML declarations with unusual encodings beyond what ElementTree handles by default.
- DTDs, external entities, and XInclude (ElementTree does not resolve external entities; XXE is not enabled).
- Directories passed as paths beyond the generic unreadable-file path.
