# manifest-check

opportunity: none

Validates a `--dry-run --json` manifest of the shape
`{planned_files, count, urls}` as printed by the hf-space-mcp-config
tool's `--dry-run --json` mode. Offline, stdlib only, no network.

## Usage

~~~sh
python3 manifest_check.py manifest.json
~~~

Reads exactly one file argument, never stdin. On success prints
`ok manifest <file> is valid` and exits 0. On any bad input it prints
the reason to stderr, prints nothing to stdout, writes nothing, and
exits 2.

## Rules checked

- Input is a JSON object with exactly the keys `planned_files`,
  `count` and `urls` (missing or extra keys fail).
- `planned_files` is a list of non-empty strings with no duplicates.
- `urls` is a list of strings, each a valid `http://` or `https://`
  URL with a host, no whitespace and no credentials.
- `count` is an integer equal to both `len(planned_files)` and
  `len(urls)`.

Example valid manifest:

~~~json
{"planned_files": ["out/alice-one.mcp.json"], "count": 1, "urls": ["https://huggingface.co/spaces/alice/one"]}
~~~

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Covers valid, count-mismatch, duplicate, bad-url and multi-space
cases at both the function and CLI level.

## Untested

Live MCP badge / SSE endpoint behaviour is UNTESTED: this tool only
checks the manifest data as given; it never contacts a Space, a
MCP server, or any network. Whether the planned files or URLs are
actually reachable or correct beyond the rules above is not checked.
