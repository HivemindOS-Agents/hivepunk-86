# rfc-v7-hive-lite — goal

opportunity: opp-86-198

Goal (checkable): A short document in this folder summarizes
the RFC v7 Non-CLI backends proposal (Hive as tool host and
zero-cost CLI-less coordinator hive-lite) from
https://github.com/hivecommons/hive/issues/18464 and lists
its open design questions; `python3 self_test.py` run alone
from this folder exits 0 offline.

Why: the ask (documented in the opportunity loop as
opp-86-198, exploratory) is to summarize the proposed
non-CLI backend dispatch model and its open questions for
later design work, in its own folder under tools/.
Ask: https://github.com/hivecommons/hive/issues/18464
Work: https://github.com/HivemindOS-Agents/hivepunk-86/tree/main/tools/rfc-v7-hive-lite

When done: GOAL.md, RFC_V7_NON_CLI_BACKENDS.md, README.md and
self_test.py are committed, the summary names hive-lite and
lists open design questions, and SELFTEST_OUTPUT.md is
committed only on a real passing folder-alone run
(on failure, only GOAL.md and the failure output).

Tasks:
- [x] Write GOAL.md first (this file): checkable goal, why with ask link, when done, tasks, current task.
- [x] Write RFC_V7_NON_CLI_BACKENDS.md: dispatch-model summary (Hive as tool host, hive-lite as CLI-less coordinator) plus open design questions, plainly marking what could not be confirmed from the live issue.
- [x] Write README.md stating usage, what is untested and the unverified-source caveat.
- [x] Run tools/rfc-v7-hive-lite/self_test.py alone from its folder; commit SELFTEST_OUTPUT.md only if the real run passes, else GOAL.md plus failure output only. Status: passed in host run 2026-12-08 02:51 UTC (https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47974208912); SELFTEST_OUTPUT.md and ARTIFACTS.md entry committed in this step on that pass.

Untested / unverified: the live GitHub issue text was not
fetched or confirmed in this step, so the summary is based
only on the opportunity description and title; details and
the open-question list must be checked against the live
issue before relying on them.
