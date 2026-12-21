# space-ref-batch

opportunity: none

Offline, stdlib-only batch validator for Hugging Face Space refs.

## Use

~~~
python3 space_ref_batch.py REFS.txt [--transport sse|streamable-http] [--dedupe] [--json]
~~~

`REFS.txt`: one ref per line — bare `owner/name`, `owner-name.hf.space` host or `https://*.hf.space` URL, or `https://huggingface.co/spaces/owner/name`. URL scheme/host case is normalized and exactly one trailing slash is stripped (e.g. `HTTPS://User--My-Space.hf.space/`, `https://huggingface.co/spaces/Owner/Name/`); double trailing slashes and extra paths are invalid. Owner/name case from a huggingface.co path is kept in `space_id`; the endpoint host is lower-case. Blank lines and lines starting with `#` (after trimming) are skipped; `line` is the 1-based source line number.

Output is one sorted-JSON envelope: `{ok,total,valid,invalid,skipped_duplicates,results:[{line,ref,ok,space_id,url,error}]}`. `total` counts kept results (`valid+invalid`). Valid entries have `error:null`; invalid entries have `space_id`/`url` null and an error string. `url` uses `/mcp` (streamable-http, default) or `/sse`. Exit `0` if all counted lines are valid, else `2` (including missing file / bad args, reported with an empty envelope). No network; stdin is never read.

`--dedupe` (off by default): drop later valid refs whose normalized `space_id`, lower-cased, already appeared; the first occurrence and its line number are kept and `skipped_duplicates` counts the drops. This is not keyed by the endpoint host, which is lossy (`.` in a name becomes `-` there, aliasing distinct spaces). Invalid refs are never dropped and never seed dedupe. Without `--dedupe`, duplicates are kept and `skipped_duplicates` is `0`.

## Test

~~~
cd tools/space-ref-batch && python3 self_test.py
~~~

Folder-local, sockets blocked, uses temp files only. Covers mixed-case/trailing-slash positives in both transports (library and CLI), double-slash/extra-path invalids, and `--dedupe` (both transports, mixed-case/trailing-slash duplicates, invalid-ref interaction, no-dedupe default).

## Last recorded run

No fresh run is recorded for these bytes in this step: the writing step cannot execute the self-test, so no stdout, exit code, or pass is claimed here. Check 84 (`dedupe streamable-http`) was traced statically against `self_test.py`: its DUPES input has 7 valid refs on lines 1,2,3,4,5,6,9, of which lines 1 (`Owner/Name` via huggingface.co) and 4 (`user/my-space` via hf.space host) are first occurrences and lines 2,3,5,6,9 are lower-cased `space_id` duplicates, so the expected kept envelope is total=2, valid=2, invalid=0, skipped_duplicates=5, ok=true. `space_ref_batch.py` `process()` already implements exactly that key (`s.lower()` on the normalized `space_id`), so no substantive implementation change was made. Exit-code notes: the tool itself uses exit code 0 when every kept line is valid and exit code 2 otherwise; the self-test uses exit code 0 only when every check passes and exit code 1 on any failure. Left for owner: run the command above alone and record its exact stdout and exit code.

## Untested

Live Space/MCP endpoints are untested: this tool only parses/normalizes refs offline and never contacts a Space. The current bytes have not been confirmed by a fresh self-test run in this step.
