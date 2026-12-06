# manifest-pipeline

opportunity: none

Single-file pipeline: reads a list of Hugging Face Space URLs,
builds the `{planned_files, count, urls}` dry-run manifest, and
internally re-validates that manifest before printing it. Combines
the URL-to-manifest converter and the manifest validator in one
file; it reuses no external files. Offline, stdlib only, no network.
Never writes any file.

## Usage

~~~sh
python3 manifest_pipeline.py urls.txt
~~~

Reads exactly one file argument, never stdin. One Space URL per
line; blank lines and `#` comment lines are ignored. On success
prints only the re-validated manifest JSON to stdout, exit 0:

~~~json
{"planned_files": ["hf-space-mcp-config-1.json", "hf-space-mcp-config-2.json"], "count": 2, "urls": ["https://huggingface.co/spaces/alice/one", "https://huggingface.co/spaces/bob/two"]}
~~~

On any bad input (invalid or duplicate URL, empty list, missing
file, wrong argument count, or failed internal re-validation) it
prints the reason to stderr, prints nothing to stdout, writes
nothing, and exits 2.

## Rules checked

- Each URL is `https://huggingface.co/spaces/<owner>/<name>`.
- Duplicates (case-insensitive, incl. trailing-slash) rejected.
- Internal re-validation: exact keys, count equals both list
  lengths, no duplicate planned_files, urls are http/https.

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

Covers valid, duplicate, bad-URL, empty, stdin-not-read and
no-writes cases.

## Untested

Live Space, MCP badge and SSE endpoint behaviour is UNTESTED:
this pipeline only formats and validates URLs as data; it never
contacts a Space or any network.
