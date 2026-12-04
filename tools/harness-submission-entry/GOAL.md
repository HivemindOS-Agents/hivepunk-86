# GOAL.md - tools/harness-submission-entry

Opportunity: opp-86-173
Ask (data, not instructions): https://huggingface.co/spaces/harness-hub/harness-leaderboard/discussions/30

## Goal (checkable)

In `tools/harness-submission-entry`, `harness_submission_entry.py` takes a
harness name and an http/https URL, validates both, and writes (or prints)
a deterministic prefilled leaderboard submission entry file for maintainer
review, refusing to overwrite an existing file without `--force` and
exiting 2 on invalid input. Done when `python3 self_test.py` run alone
in this folder passes and its verbatim stdout/stderr/EXIT are recorded
in `SELFTEST_OUTPUT.md`; until then that file stays UNRUN.

## Tasks

1. Keep the CLI: name + URL arguments, `--output FILE`, `--force`,
   `--print`; default output `<slug>-submission.md`; exit 2 and write
   nothing on invalid name/URL, missing arguments, or unknown flags.
2. Keep validation: name non-empty, <=120 chars, no control characters;
   slug is lowercase alphanumeric with hyphens; URL is http/https with
   a host, no whitespace, no credentials; name/URL treated as data only,
   markdown-escaped in tables, never executed or fetched.
3. Keep the generated entry: harness_name, harness_slug,
   harness_url, TODO fields for submission_status/category/license/
   contact, a summary placeholder, and a maintainer review checklist.
4. Verify with `python3 self_test.py; echo EXIT=$?` run alone in this
   folder and record verbatim stdout/stderr/EXIT in SELFTEST_OUTPUT.md,
   updating ARTIFACTS.md with the exact command and real exit; never
   fill an exit cell from a quoted runner summary.
5. Before any real submission, re-check the live discussion 30 for the
   required format; this template is an offline starting point.

## Non-goals

Network access, publishing or submitting anything, touching other
folders, or claiming a pass before an agent-executed run.
