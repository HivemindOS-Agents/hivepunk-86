# Self-test of workflow-sync-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-11T06:23:48Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48727892871
- Tested commit: 61029b29c79e3812e6579b7e6818c2f9354accfb
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok 25. bad args ['--source='] exit2 empty stdout
ok 26. bad args ['--dest'] exit2 empty stdout
ok 27. bad args ['--sync=x'] exit2 empty stdout
ok 28. bad args ['--json=x'] exit2 empty stdout
ok 29. bad args ['--json', '--bogus'] exit2 empty stdout
ok 30. plain mode missing source exit1 not crash
ok 31. json missing source exit1 parseable
all checks passed
~~~
