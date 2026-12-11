# Self-test of workflow-sync-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-11T09:47:35Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48757379702
- Tested commit: bbf17020804b348a0b82030d81565aa3661caeaf
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok 54. bad args ['--quiet=x'] exit2 empty stdout
ok 55. bad args ['--diff=x'] exit2 empty stdout
ok 56. bad args ['--diff', '--bogus'] exit2 empty stdout
ok 57. bad args ['--quiet', '--bogus'] exit2 empty stdout
ok 58. bad args ['--json', '--bogus'] exit2 empty stdout
ok 59. bad args ['--diff', '--json=x'] exit2 empty stdout
ok 60. bad args ['extra'] exit2 empty stdout
all checks passed
~~~
