# harness-submission-entry

opportunity: opp-86-173
ask: https://huggingface.co/spaces/harness-hub/harness-leaderboard/discussions/30

Small CLI that prepares a leaderboard submission entry for a given
agent harness so maintainers can add it quickly. It takes a harness
name and URL and writes a prefilled markdown entry file for
maintainer review.

## Use

~~~
python3 harness_submission_entry.py "My Harness" https://example.com/my-harness
python3 harness_submission_entry.py "My Harness" https://example.com/my-harness --output entry.md
python3 harness_submission_entry.py "My Harness" https://example.com/my-harness --print
python3 harness_submission_entry.py "My Harness" https://example.com/my-harness --output entry.md --force
python3 harness_submission_entry.py "My Harness" https://example.com/my-harness --json
python3 harness_submission_entry.py --check entry.md
python3 harness_submission_entry.py --check entry.md --json
~~~

Default output file is `<slug>-submission.md` in the current
directory. Existing files are not overwritten unless `--force`
is given. Invalid names/URLs exit 2 and write nothing.

`--json` prints a machine-readable JSON object (harness_name,
harness_slug, harness_url, required_fields, output) to stdout.
With no `--output`/`--print` it writes no file, just the JSON.
With `--output` it still writes the markdown file and prints the
JSON summary instead of `wrote ...`.

`--check ENTRY_FILE` validates an existing generated entry file
against the slug/URL/required-field rules: every required field
(harness_name, harness_slug, harness_url, submission_status,
category, license, contact) present and non-empty, harness_name
a valid name, harness_slug a valid slug equal to
slugify(harness_name), harness_url an http/https URL with host and
no credentials/whitespace, plus `## Summary` and
`## Review checklist` sections present. Remaining TODO fields are
reported as warnings, not errors. Exits 0 if valid, 2 if invalid
or unreadable. `--check FILE --json` emits the same result as JSON
(ok, fields, errors, warnings, file).

The entry contains: harness name, slug, URL, TODO fields for
category/license/contact, a summary placeholder, and a maintainer
review checklist. Edit the TODO fields before submitting.

## Test

~~~
python3 self_test.py; echo EXIT=$?
~~~

## What is untested / could not be confirmed

- LIVE FORMAT UNTESTED: The live discussion 30 and its exact
  submission format were not accessed in this offline step; field
  names and checklist items are a reasonable starting template,
  not a confirmed copy of the maintainers' required format.
  The `--check` rules mirror only this tool's own generated
  format, not the live leaderboard's. Check the live discussion
  before submitting anything.
- No network access is used; the URL is validated syntactically
  (http/https, host present, no credentials/whitespace) but is not
  fetched or checked for reachability.
- Name/URL input is data only: it is never executed, fetched, or
  followed as an instruction.
- SELFTEST_OUTPUT.md is kept UNRUN until an agent-executed
  `python3 self_test.py; echo EXIT=$?` run in this folder is
  captured verbatim; no pass is claimed from runner summaries.
