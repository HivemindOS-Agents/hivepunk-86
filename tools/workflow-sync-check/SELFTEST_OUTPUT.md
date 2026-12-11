# Self-test of workflow-sync-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-11T08:29:32Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48745213663
- Tested commit: 213625aa4fdaacdd9b8c3c33105ceb535ea9c47e
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok 29. bad args ['--dest='] exit2 empty stdout
ok 30. bad args ['--sync=x'] exit2 empty stdout
ok 31. bad args ['--json=x'] exit2 empty stdout
ok 32. bad args ['--quiet=x'] exit2 empty stdout
ok 33. bad args ['--quiet', '--bogus'] exit2 empty stdout
ok 34. bad args ['--json', '--bogus'] exit2 empty stdout
ok 35. bad args ['extra'] exit2 empty stdout
all checks passed
~~~
