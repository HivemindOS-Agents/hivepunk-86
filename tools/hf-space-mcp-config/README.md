# hf-space-mcp-config

opportunity: none

Generates a ready MCP client config (JSON) plus a verification checklist from a public Hugging Face Space URL. Built from the 2026-12-04 research note `research/2026-12-04-hugging-face-mcp-server-and-spaces-as-mcp.md` (Spaces-as-MCP: a public Space with a visible MCP badge can be added as a callable tool).

Stdlib only, no network access: the URL is validated as data and never fetched.

## Usage

~~~sh
python3 hf_space_mcp_config.py https://huggingface.co/spaces/<owner>/<name>
python3 hf_space_mcp_config.py https://huggingface.co/spaces/<owner>/<name> --json
~~~

Default mode prints the JSON config followed by a checklist. `--json` prints only the config. Non-Hugging-Face hosts, non-Space paths, non-https schemes, and URLs with credentials are rejected with exit 2 and no config is printed.

Example input (used in the self-test): `https://huggingface.co/spaces/drifterpixel/my-space`

Output config shape:

~~~json
{
  "mcpServers": {
    "drifterpixel/my-space": {
      "url": "https://drifterpixel-my-space.hf.space/gradio_api/mcp/sse",
      "transport": "sse",
      "space_id": "drifterpixel/my-space",
      "space_url": "https://huggingface.co/spaces/drifterpixel/my-space"
    }
  }
}
~~~

## Self-test

~~~sh
python3 self_test.py; echo EXIT=$?
~~~

Covers a valid Space URL, trailing slash, bad host, non-Space paths, missing/extra segments, credentials, http scheme, config shape, subdomain slugification, checklist contents, determinism, and CLI exit codes.

## Untested

LIVE MCP BADGE / SSE ENDPOINT: UNTESTED. No live Space was opened and no MCP client was connected during this step, so the derived `https://<owner>-<name>.hf.space/gradio_api/mcp/sse` endpoint, the badge's presence, and client compatibility are all unconfirmed. Confirm with a real badged Space before relying on the generated config (GOAL.md task 4). If a Space exposes a different MCP path, edit the `url` in the generated JSON.
