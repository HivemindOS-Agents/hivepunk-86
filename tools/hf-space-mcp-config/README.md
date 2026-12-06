# hf-space-mcp-config

opportunity: opp-86-183

Generates a ready MCP client config (JSON) plus a verification checklist from a public Hugging Face Space URL. Built from the 2026-12-04 research note `research/2026-12-04-hugging-face-mcp-server-and-spaces-as-mcp.md` (Spaces-as-MCP: a public Space with a visible MCP badge can be added as a callable tool).

Stdlib only, no network access: URLs are validated as data and never fetched.

## Usage — single Space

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

## Usage — batch mode

~~~sh
python3 hf_space_mcp_config.py --batch rows.jsonl --output-dir out
python3 hf_space_mcp_config.py --batch rows.csv --output-dir out --force --json
~~~

Input formats:

- `.jsonl` / `.ndjson`: each non-blank line is either a JSON string containing the Space URL, or a JSON object with a `url` or `space_url` field.
- `.csv`: header row must contain a `url` or `space_url` column; each subsequent row supplies one Space URL.

Semantics:

- Every row is validated with the same rules as single mode **before anything is written**. Any bad row (bad host/path/scheme, credential, malformed JSON, missing URL field/column, unsupported extension) exits 2 and writes nothing — including for good rows in the same file.
- Duplicate Space ids (compared case-insensitively) and duplicate output filenames (slug collisions, e.g. `my_owner/name` vs `my-owner/name`) are rejected with exit 2 and nothing written.
- Existing target files are refused without `--force` (exit 2, nothing written); with `--force` they are overwritten.
- `--batch` without `--output-dir` exits 2. On success, one `<owner>-<name>.mcp.json` per Space is written to the output directory (created if needed), each containing that Space's config JSON. `--json` prints a summary `{count, output_dir, files, space_ids}`; default prints one `ok <space_id> -> <path>` line per Space plus a total.

## Self-test

~~~sh
python3 self_test.py; echo EXIT=$?
~~~

Covers a valid Space URL, trailing slash, bad host, non-Space paths, missing/extra segments, credentials, http scheme, config shape, subdomain slugification, checklist contents, determinism, CLI exit codes, and batch mode (JSONL and CSV generation, `--json` summary, duplicate/slug-collision rejection, bad/malformed/missing-URL rows writing nothing, overwrite refusal, `--force`, missing `--output-dir`, positional-URL rejection, unsupported format).

## Untested

LIVE MCP BADGE / SSE ENDPOINT: UNTESTED. No live Space was opened and no MCP client was connected during this step, so the derived `https://<owner>-<name>.hf.space/gradio_api/mcp/sse` endpoint, the badge's presence, and client compatibility are all unconfirmed. Confirm with a real badged Space before relying on the generated configs (GOAL.md task 4). If a Space exposes a different MCP path, edit the `url` in the generated JSON.
