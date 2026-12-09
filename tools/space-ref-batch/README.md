# space-ref-batch

opportunity: none

Offline, stdlib-only batch validator for Hugging Face Space refs.

## Use

~~~
python3 space_ref_batch.py REFS.txt [--transport sse|streamable-http] [--dedupe] [--json]
~~~

`REFS.txt`: one ref per line — bare `owner/name`, `owner-name.hf.space` host or `https://*.hf.space` URL, or `https://huggingface.co/spaces/owner/name`. URL scheme/host case is normalized and exactly one trailing slash is stripped (e.g. `HTTPS://User--My-Space.hf.space/`, `https://huggingface.co/spaces/Owner/Name/`); double trailing slashes and extra paths are invalid. Owner/name case from a huggingface.co path is kept in `space_id`; the endpoint host is lower-case. Blank lines and lines starting with `#` (after trimming) are skipped; `line` is the 1-based source line number.

Output is one sorted-JSON envelope: `{ok,total,valid,invalid,skipped_duplicates,results:[{line,ref,ok,space_id,url,error}]}`. `total` counts kept results (`valid+invalid`). Valid entries have `error:null`; invalid entries have `space_id`/`url` null and an error string. `url` uses `/mcp` (streamable-http, default) or `/sse`. Exit `0` if all counted lines are valid, else `2` (including missing file / bad args, reported with an empty envelope). No network; stdin is never read.

`--dedupe` (off by default): drop later valid refs whose normalized lower-cased endpoint identity (host derived from `space_id`, same as used for valid `url`s) already appeared; the first occurrence and its line number are kept and `skipped_duplicates` counts the drops. Invalid refs are never dropped and never seed dedupe. Without `--dedupe`, duplicates are kept and `skipped_duplicates` is `0`.

## Test

~~~
python3 self_test.py
~~~

Folder-local, sockets blocked, uses temp files only. Covers mixed-case/trailing-slash positives in both transports (library and CLI), double-slash/extra-path invalids, and `--dedupe` (both transports, mixed-case/trailing-slash duplicates, invalid-ref interaction, no-dedupe default).

## Untested

Live Space/MCP endpoints are untested: this tool only parses/normalizes refs offline and never contacts a Space.
