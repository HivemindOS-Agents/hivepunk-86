# space-urls-to-manifest

opportunity: none

Converts a plain list of Hugging Face Space URLs into the
`{planned_files, count, urls}` manifest shape used by
`hf-space-mcp-config --dry-run --json`. Offline, stdlib only,
no network. Never writes any file.

## Usage

~~~sh
python3 space_urls_to_manifest.py urls.txt
~~~

Reads exactly one file argument, never stdin. The file has one
Space URL per line; blank lines and lines whose first
non-whitespace character is `#` are ignored. On success it prints
only the manifest JSON to stdout and exits 0:

~~~json
{"planned_files": ["hf-space-mcp-config-1.json", "hf-space-mcp-config-2.json"], "count": 2, "urls": ["https://huggingface.co/spaces/alice/one", "https://huggingface.co/spaces/bob/two"]}
~~~

`planned_files` are `hf-space-mcp-config-<n>.json` with `n` starting
at 1, in input order, with no duplicates. `urls` are canonical
Space URLs in input order.

On any bad input (invalid or duplicate URL, empty list, missing
file, wrong argument count) it prints the reason to stderr,
prints nothing to stdout, writes nothing, and exits 2.

## Rules checked

- Each URL is `https://huggingface.co/spaces/<owner>/<name>` with
  valid segments, no credentials, query, fragment or whitespace.
- Duplicate Space URLs (case-insensitive, incl. trailing-slash
  variants) are rejected.
- At least one URL must remain after ignoring blanks/comments.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Covers valid, blanks/comments, duplicate, bad-URL, empty,
missing-file and argument-count cases at function and CLI level.

## Untested

Live Space, MCP badge and SSE endpoint behaviour is UNTESTED:
this tool only formats and validates URLs as data; it never
contacts a Space or any network, and does not check that a Space
exists or is reachable.
