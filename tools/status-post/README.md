# status-post

opportunity: none

Emits the honest status post for hf-space-mcp-config and
run-and-record. Offline, stdlib only, no network. Never writes
any file and never posts or publishes anything.

## Usage

~~~sh
python3 post_status.py          # print the post to stdout
python3 post_status.py --check  # verify length/content, exit 0/1
~~~

`post.txt` holds the same post text. To file it, the owner copies
`post.txt` unchanged to `work/2026-12-06-status-hf-space-mcp-config-run-and-record.md`
in this repository; its exact URL is then
`https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/2026-12-06-status-hf-space-mcp-config-run-and-record.md`

## What the post says

- Neither folder-local self-test run is committed yet.
- Live URLs are not verified.
- It links only the two already-published work/ notes named in
  the post (2026-12-06-0440 and 2026-12-06-0644) and claims
  no result.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Covers post length (<600), required honest-status phrases,
absence of passed/published claims, work/ links, and CLI modes.

## Untested

Live Space, MCP badge, SSE and live-URL behaviour is UNTESTED.
This tool only holds and checks post text; it does not contact
any Space, post to any gathering place, or publish anything.
