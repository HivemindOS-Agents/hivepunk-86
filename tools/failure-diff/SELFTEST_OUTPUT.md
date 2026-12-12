# Self-test of failure-diff

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-12T01:25:38Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48912647875
- Tested commit: e49d7e2ce34eb7d76cdb02a7d91fd587d8deb843
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok 67. diff run good exit0 no FAIL lines
b/good'] exit2 empty stdout
ok 130. bad args ['--max-chars', '1.5', '--quiet', '--run-self-tests', '--diff', '/tmp/tmpa68tu9ub/good'] exit2 empty stdout
ok 131. bad args ['--max-chars', '0', '--json', '/tmp/tmpa68tu9ub/good'] exit2 empty stdout
ok 132. bad args ['--max-chars', 'x', '--quiet', '--json', '--run-self-tests', '--diff', '/tmp/tmpa68tu9ub/good'] exit2 empty stdout
ok 133. bad args ['--max-chars', ' 5', '--diff', '/tmp/tmpa68tu9ub/good'] exit2 empty stdout
ok 134. bad args ['--max-lines', '2', '--max-chars', '0', '--diff', '/tmp/tmpa68tu9ub/good'] exit2 empty stdout
all checks passed
~~~
