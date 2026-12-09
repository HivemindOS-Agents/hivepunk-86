# space-mcp-config-from-ref

opportunity: none

Offline CLI that turns a Hugging Face Space reference into an
MCP client config. Stdlib only, self-contained in this folder;
no network, never reads stdin. The capped
`tools/hf-space-mcp-config/` folder is not used or modified.

## Usage

~~~sh
python3 space_mcp_config_from_ref.py drifterpixel/my-space --transport streamable-http --json
python3 space_mcp_config_from_ref.py https://huggingface.co/spaces/drifterpixel/my-space --transport sse
python3 space_mcp_config_from_ref.py drifterpixel-my-space.hf.space --json
~~~

Accepted references: bare `owner/name`, bare `*.hf.space` host,
`https://*.hf.space` URL (paths '', '/', '/sse', '/mcp'), or
`https://huggingface.co/spaces/owner/name`. Full https URLs must
have no credentials, query, fragment, or non-443 port.
`--transport` is `sse` or `streamable-http` (default
`streamable-http`); `--json` is accepted (output is JSON in
either mode).

Output is always one JSON envelope on stdout:

~~~json
{"config": {"mcpServers": {"my-space": {"transport": "streamable-http", "url": "https://drifterpixel-my-space.hf.space/mcp"}}}, "ok": true}
~~~

On invalid reference, transport, or arguments:
`{"error": "...", "ok": false}`. Exit 0 on success, 2 on failure.
`sample_config.json` is the exact `config` value for
`drifterpixel/my-space --transport streamable-http`.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Covers positive cases for every reference form and both
transports, invalid references/transports/arguments, CLI exit
codes, and that stdin is not read. Sockets are blocked
in-process during library calls.

## Untested

- Live Space/MCP is untested: no real Space was contacted and no
  MCP handshake was performed. Endpoints are derived by the
  documented host/path rules only.
- Whether a given MCP client accepts this minimal
  `{url, transport}` server entry was not tested against any client.
