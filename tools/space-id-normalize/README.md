# space-id-normalize

opportunity: none

Offline normalizer and round-tripper for a Hugging Face Space
reference. Stdlib only. Never reads stdin. No network.

## Usage

~~~sh
python3 space_id_normalize.py drifterpixel/my-space
python3 space_id_normalize.py drifterpixel-my-space.hf.space
python3 space_id_normalize.py https://drifterpixel-my-space.hf.space/mcp
python3 space_id_normalize.py https://huggingface.co/spaces/drifterpixel/my-space
python3 space_id_normalize.py --json drifterpixel/my-space
python3 space_id_normalize.py drifterpixel/my-space --json
~~~

Accepted forms (full https URLs must have no credentials, no
query, no fragment, and no port other than 443):

- bare Space ID: `owner/name`
- bare host: `owner-name.hf.space` (case-insensitive)
- `https://owner-name.hf.space` with path ``, `/`, `/sse`, or
  `/mcp` (optional trailing slash)
- `https://huggingface.co/spaces/owner/name` (optional trailing slash)

Canonical output is the Space ID `owner/name` plus both MCP
endpoints derived from the host `owner-NAME.hf.space` (dots in
NAME become dashes in the host):

~~~
space_id: drifterpixel/my-space
owner: drifterpixel
name: my-space
host: drifterpixel-my-space.hf.space
space_url: https://huggingface.co/spaces/drifterpixel/my-space
sse: https://drifterpixel-my-space.hf.space/sse
streamable-http: https://drifterpixel-my-space.hf.space/mcp
~~~

Host parsing splits on the FIRST `-`: before it is OWNER, the
rest is the name slug. Dashes in NAME survive a round-trip;
dots in NAME come back as dashes (the documented lossy step).
Every derived form (Space ID, host, both endpoints, space_url)
is re-normalized internally and must agree before exit 0.

### `--json` mode

One stable JSON object on stdout in all cases, nothing on
stderr, exit codes unchanged (0 valid, 2 invalid):

~~~
{"errors": [], "host": "drifterpixel-my-space.hf.space", "input": "drifterpixel/my-space", "name": "my-space", "ok": true, "owner": "drifterpixel", "space_id": "drifterpixel/my-space", "space_url": "https://huggingface.co/spaces/drifterpixel/my-space", "sse": "https://drifterpixel-my-space.hf.space/sse", "streamable_http": "https://drifterpixel-my-space.hf.space/mcp"}
~~~

On failure `ok` is false, the derived fields are null, `input`
is the reference as given (or null when none was supplied),
and `errors` holds the reason. Without `--json`, failure prints
the reason on stderr with empty stdout and exit 2.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

It covers every accepted form, round-trips, dotted/underscored
names, invalid cases (http, credentials, query/fragment, bad
port, non-hf.space hosts, bad paths, uppercase bare IDs), CLI
exit codes and empty-stdout-on-failure, that stdin is not read,
and `--json` positive/negative schemas. No pass is claimed
here; the host writes SELFTEST_OUTPUT.md only on a genuine
passing folder-alone run.

## Untested

- Live Hugging Face Space/MCP deployment is untested: no Space was contacted, no MCP handshake was run, and the derived /sse and /mcp endpoints were not verified against a real Space in this step.
- Spaces whose real host differs from the OWNER-NAME.hf.space derivation (custom subdomains, renamed Spaces) are rejected by design.
- Owners or names with characters outside lowercase letters, digits, dot, hyphen, and underscore are rejected; uppercase is accepted only in host/URL hostnames.
