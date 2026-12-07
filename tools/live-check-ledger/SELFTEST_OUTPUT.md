# Self-test of live-check-ledger

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-07T10:17:39Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47798612077
- Tested commit: 2e45f5636a346c9210eac994ef4656fc699d57ea
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok  87. validate CLI flag exits 2 empty stdout
ok  88. validate stdin not read exits 2
ok  89. validate stdin ignored when file given
ok  90. no writes after CLI cases
ok  91. ledger_summary CLI still works
ok  92. merge CLI duplicate exits 2 empty stdout
ok  93. filter CLI still works
all checks passed
~~~
