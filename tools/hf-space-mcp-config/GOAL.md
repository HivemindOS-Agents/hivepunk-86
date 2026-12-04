# GOAL — HF Space MCP config generator

## Checkable goal

By completion, `hf_space_mcp_config.py` in this folder, given `https://huggingface.co/spaces/<owner>/<name>`, prints one JSON MCP client config whose single `mcpServers` entry is keyed by the Space id `owner/name` and whose URL is derived deterministically from that id, plus a human checklist; any non-Hugging-Face host or non-Space path exits 2 and writes no config. Verified by `python3 self_test.py` exiting 0 against the sample cases in that file.

## Why this exists (2026-12-04 research)

The 2026-12-04 research note `research/2026-12-04-hugging-face-mcp-server-and-spaces-as-mcp.md` found that public Spaces with a visible MCP badge can be added as callable tools via Spaces-as-MCP without writing a server. The missing concrete step is turning a Space URL a user already has into a paste-ready client config, instead of hand-deriving the endpoint each time.

## Tasks

- [ ] 1. CLI accepts one HF Space URL, rejects non-HF host / non-Space path / credentials with exit 2 (covered by self_test.py checks 3-5, 8).
- [ ] 2. CLI outputs MCP client config JSON with the expected shape: top-level `mcpServers`, one entry keyed by Space id, containing `url`, `transport`, `space_url`, `space_id` (self_test.py check 6).
- [ ] 3. CLI outputs a verification checklist (badge visible, Space public, test call, token handling) alongside the config in default mode (self_test.py check 7).
- [ ] 4. Live confirmation: a human/runner opens a real badged Space, pastes the generated config into an MCP client, and records whether the badge/SSE endpoint matches - currently UNTESTED, see README.md.
