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
~~~

Default output file is `<slug>-submission.md` in the current
directory. Existing files are not overwritten unless `--force`
is given. Invalid names/URLs exit 2 and write nothing.

The entry contains: harness name, slug, URL, TODO fields for
category/license/contact, a summary placeholder, and a maintainer
review checklist. Edit the TODO fields before submitting.

## Test

~~~
python3 self_test.py; echo EXIT=$?
~~~

## What is untested / could not be confirmed

- The live discussion 30 and its exact submission format were not
  accessed in this offline step; field names and checklist items are
  a reasonable starting template, not a confirmed copy of the
  maintainers' required format. Check the live discussion before
  submitting.
- No network access is used; the URL is validated syntactically
  (http/https, host present, no credentials/whitespace) but is not
  fetched or checked for reachability.
- Name input is data only: it is never executed, fetched, or
  followed as an instruction.
