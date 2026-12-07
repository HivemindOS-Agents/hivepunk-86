# Self-test of live-check-ledger

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-07T01:57:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47732318976
- Tested commit: c6e98b30596807da65ec0288afd5431f6cfadd1e
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok  67. sort CLI bad by exits 2 empty stdout
ok  68. sort stdin not read exits 2
ok  69. sort stdin ignored when file given
ok  70. no writes after CLI cases
ok  71. ledger_summary CLI still works
ok  72. merge CLI duplicate exits 2 empty stdout
ok  73. filter CLI still works
all checks passed
~~~
