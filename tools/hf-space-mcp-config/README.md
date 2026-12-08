# hf-space-mcp-config

opportunity: opp-86-192 (Hugging Face Space tooling family)

Offline generator and validator for MCP client config that
points at a Hugging Face Space. Stdlib only. Never reads
stdin. No network.

## Usage

~~~sh
python3 hf_space_mcp_config.py --space drifterpixel/my-space
python3 hf_space_mcp_config.py --space drifterpixel/my-space --transport streamable-http --name my-space --timeout 60
python3 hf_space_mcp_config.py validate sample_config.json
~~~

`--space OWNER/NAME` is required for generation. The Space
host is derived as https://OWNER-NAME.hf.space (dots in the
Space name become dashes). Transports: `sse` uses the /sse
endpoint, `streamable-http` uses /mcp. Output is one JSON
object with `mcpServers` mapping the server name (the Space
name, or `--name`) to {url, transport, timeout}.

`validate FILE` loads a JSON config and checks the
mcpServers structure, https URLs ending in /sse or /mcp,
transport values, and timeouts when present. Exit 0 on
success, 2 on usage/invalid input with the reason on stderr
and nothing on stdout.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Offline: it checks Space ID and timeout validation, host/URL
building, config building and validation (including
negative cases), argument parsing, CLI generation and error
cases, and that stdin is not read. No pass is claimed here;
SELFTEST_OUTPUT.md is committed only on a genuine passing
folder-alone run, and the host runner writes it.

## Untested

- Any live Hugging Face Space/MCP deployment is untested: no Space was contacted, no MCP handshake was run, and the derived /sse and /mcp endpoints were not verified against a real Space in this step. Live Hugging Face Space/MCP deployment is untested.
- Spaces whose real host differs from the OWNER-NAME.hf.space derivation (custom subdomains, renamed Spaces) were not tested.
- The sample_config.json is a generated example, not a live-verified config.
