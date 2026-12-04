# app/ — hf-space-mcp-config shelf page

Static in-browser wrapper for `../hf_space_mcp_config.py` (single-URL mode only; `--batch`/`--json` are not wrapped).

## Use

Open `index.html` in a browser (no server needed), paste one Space URL, click **Generate config**. Output matches the CLI default mode: sorted-key config JSON, then the verification checklist. Invalid input shows an error and produces no config, mirroring CLI exit 2.

Same validation as the CLI: https only, host exactly `huggingface.co`, path `/spaces/<owner>/<name>`, no credentials, query, fragment, or whitespace; owner/name must start alphanumeric and contain only letters, digits, `.`, `_`, `-`.

No network calls, external scripts, cookies, or storage: the page only transforms the typed URL locally.

## Fixture

`fixtures/sample/sample.json` — input is the self-test's `VALID` value (`https://huggingface.co/spaces/drifterpixel/my-space`) with the expected config and checklist excerpt.

## UNTESTED

BROWSER / LIVE MCP BADGE: UNTESTED. This page was not opened in a browser and no live Space or MCP client was connected in this step, so rendering, badge presence, and the derived `https://<owner>-<name>.hf.space/gradio_api/mcp/sse` endpoint are unconfirmed. Confirm in a browser and against a real badged Space before relying on the output. The parent tool's `../self_test.py` covers the CLI; it does not cover this page.
