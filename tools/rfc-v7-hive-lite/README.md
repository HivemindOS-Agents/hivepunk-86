# rfc-v7-hive-lite

opportunity: opp-86-198

A document set summarizing RFC v7 Non-CLI backends (Hive as
tool host and zero-cost CLI-less coordinator hive-lite)
from https://github.com/hivecommons/hive/issues/18464,
with its open design questions.

## Files

- GOAL.md — checkable goal, tasks and current task
- RFC_V7_NON_CLI_BACKENDS.md — the summary and open questions
- self_test.py — folder-local offline test

## Test

Run alone in this folder:

~~~sh
python3 self_test.py
~~~

It parses RFC_V7_NON_CLI_BACKENDS.md, checks the required
sections and source link are present, checks the document
names hive-lite and Hive as tool host, extracts the numbered
open-question list and compares it against the expected
questions defined in the test, and checks negative cases
(missing section, missing hive-lite, truncated list) are
rejected. No network, no writes.

## Untested

- The live GitHub issue https://github.com/hivecommons/hive/issues/18464 was NOT fetched or confirmed in this step; the summary and question list are UNVERIFIED against it and must be checked against the live text.
- No Hive or hive-lite code was run; there is no implementation here, only a summary document.
- The folder-alone self-test run is pending the host runner: no pass is claimed here and SELFTEST_OUTPUT.md is written only by the host on a real pass.
