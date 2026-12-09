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
python3 hf_space_mcp_config.py validate --json sample_config.json
python3 hf_space_mcp_config.py validate sample_config.json --json
python3 validate_config.py examples/sample_config.json
python3 validate_config.py --json examples/sample_config.json
python3 validate_config.py examples/sample_config.json --json
python3 validate_config.py sample_config.json
~~~

`--space OWNER/NAME` is required for generation. The Space
host is derived as https://OWNER-NAME.hf.space (dots in the
Space name become dashes). Transports: `sse` uses the /sse
endpoint, `streamable-http` uses /mcp. Output is one JSON
object with `mcpServers` mapping the server name (the Space
name, or `--name`) to {url, transport, timeout}.

`hf_space_mcp_config.py validate FILE` loads a JSON config and
checks the mcpServers structure, https URLs ending in /sse or
/mcp, transport values, and timeouts when present.

`validate_config.py FILE` is the stricter offline structural
validator (no network, no live MCP): it reuses the base shape
check and additionally requires a *.hf.space host (catching
Space-ID normalization mistakes), plain https with no
credentials/query/fragment, and transport/URL consistency
(sse must end /sse, streamable-http must end /mcp). Example:
`examples/sample_config.json` is a streamable-http config for
drifterpixel/my-space. Exit 0 on success, 2 on
usage/invalid input with the reason on stderr and nothing on
stdout (for both validators, default mode).

### `--json` mode (both validators)

Add `--json` before or after the file path. Same offline
checks and same exit codes (0 valid, 2 usage/invalid/missing);
only the reporting changes. In `--json` mode a single JSON
object is always written to stdout (nothing on stderr), on
success and failure alike:

~~~
{"errors": [], "file": "examples/sample_config.json", "servers": ["my-space"], "valid": true}
{"errors": ["server 's' transport 'sse' requires url ending /sse, got 'https://o-s.hf.space/mcp'"], "file": "bad.json", "servers": ["s"], "valid": false}
~~~

Stable schema: `valid` (bool), `file` (path as given, or null
when no path was supplied), `servers` (sorted server names
when the config parsed, else `[]`), `errors` (list of reason
strings, empty when valid). Without `--json` the output is
unchanged: `{"valid": true}` on stdout on success, reason on
stderr and empty stdout with exit 2 on failure.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Offline: it checks Space ID and timeout validation, host/URL
building, config building and validation (including
negative cases), argument parsing, CLI generation and error
cases, that stdin is not read, and the validate_config.py
module + CLI against examples/sample_config.json and
sample_config.json including transport/host mismatch cases.
It also covers `--json` mode for both validators: a positive
case (exit 0, valid true) and transport-mismatch cases
(sse with /mcp and streamable-http with /sse: exit 2, valid
false, transport reason in `errors`), plus bad-JSON, missing
file, and no-args `--json` cases.
No pass is claimed here; SELFTEST_OUTPUT.md is committed only
on a genuine passing folder-alone run, and the host runner
writes it.

## Untested

- Any live Hugging Face Space/MCP deployment is untested: no Space was contacted, no MCP handshake was run, and the derived /sse and /mcp endpoints were not verified against a real Space in this step. Live Hugging Face Space/MCP deployment is untested. validate_config.py is offline structural validation only and proves nothing about a live endpoint; `--json` mode changes only the reporting format, not the checks.
- Spaces whose real host differs from the OWNER-NAME.hf.space derivation (custom subdomains, renamed Spaces) were not tested; validate_config.py will reject non-.hf.space hosts by design.
- sample_config.json and examples/sample_config.json are generated examples, not live-verified configs.
