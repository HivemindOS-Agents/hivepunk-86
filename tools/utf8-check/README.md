# utf8-check

opportunity: none

Validates UTF-8 in files and stdin text (Python standard library only). For each input it reports byte length, valid/invalid status, the number of invalid sequences with byte offsets and reasons, and a replacement-safe preview (invalid bytes shown as the Unicode replacement character).

## Usage

~~~sh
python3 utf8_check.py FILE [FILE ...]
python3 utf8_check.py --json FILE
python3 utf8_check.py                 # reads stdin when no files are given
python3 utf8_check.py -               # '-' also means stdin
python3 utf8_check.py --stdin FILE    # check the file plus stdin
cat data.txt | python3 utf8_check.py --json
~~~

Text output example:

~~~text
bad.bin: invalid bytes=2 invalid_sequences=2
  offset=0 end=1 reason=invalid start byte
  offset=1 end=2 reason=invalid start byte
~~~

`--json` prints `{"results": [...]}` with sorted keys (`sort_keys=True`), one result per input with `source`, `bytes`, `valid`, `invalid_sequences`, `errors` (`offset`, `end`, `reason`), and `preview`.

## Exit codes

- `0` — all inputs are valid UTF-8.
- `1` — at least one input contains invalid UTF-8.
- `2` — bad arguments (argparse), a missing file, or an unreadable input (also takes precedence over 1 when both occur).

## Library use

~~~python
import utf8_check
utf8_check.validate_bytes(b"bytes", source="<bytes>")  # result dict
utf8_check.validate_file("path/to/file")                 # raises OSError if unreadable
utf8_check.main(["--json", "file.txt"])                  # returns the exit code
~~~

## Verification

Run the self-test alone (it imports `utf8_check` directly, with no socket and no `sys.path`, and creates runtime fixtures in a temporary directory inside this folder):

~~~sh
cd tools/utf8-check && python3 self_test.py
~~~

No run was executed in the step that wrote this tool, so no pass and no exact stdout/exit are claimed here; the owner should run the command above and record its exact output.

## Untested

- Very large files and streaming/partial reads (whole input is read into memory).
- Non-UTF-8 stdin encodings beyond the byte-level checks, and broken-pipe behaviour.
- Filenames with unusual characters in text (non-JSON) output; JSON output uses `ensure_ascii=False`.
- Permission-denied and directory-as-input errors beyond the generic `OSError` -> exit 2 path (covered only via missing files).
