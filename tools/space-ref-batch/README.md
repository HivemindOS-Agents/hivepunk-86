# space-ref-batch

opportunity: none

Offline, stdlib-only batch validator for Hugging Face Space refs.

## Use

~~~
python3 space_ref_batch.py REFS.txt [--transport sse|streamable-http] [--json]
~~~

`REFS.txt`: one ref per line — bare `owner/name`, `owner-name.hf.space` host or `https://*.hf.space` URL, or `https://huggingface.co/spaces/owner/name`. URL scheme/host case is normalized and exactly one trailing slash is stripped (e.g. `HTTPS://User--My-Space.hf.space/`, `https://huggingface.co/spaces/Owner/Name/`); double trailing slashes and extra paths are invalid. Owner/name case from a huggingface.co path is kept in `space_id`; the endpoint host is lower-case. Blank lines and lines starting with `#` (after trimming) are skipped; `line` is the 1-based source line number.

Output is one sorted-JSON envelope: `{ok,total,valid,invalid,results:[{line,ref,ok,space_id,url,error}]}`. Valid entries have `error:null`; invalid entries have `space_id`/`url` null and an error string. `url` uses `/mcp` (streamable-http, default) or `/sse`. Exit `0` if all counted lines are valid, else `2` (including missing file / bad args, reported with an empty envelope). No network; stdin is never read.

## Test

~~~
python3 self_test.py
~~~

Folder-local, sockets blocked, uses temp files only. Covers mixed-case/trailing-slash positives in both transports (library and CLI) and double-slash/extra-path invalids.

## Untested

Live Space/MCP endpoints are untested: this tool only parses/normalizes refs offline and never contacts a Space.
