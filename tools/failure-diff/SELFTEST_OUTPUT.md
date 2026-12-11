# Self-test of failure-diff

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-11T17:39:06Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48838486575
- Tested commit: 9fc010d1d06623b29c627cdf86750e545ec9ff10
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok 42. diff run good exit0 no FAIL lines
 bad args ['--max-lines=0', '--diff', '/tmp/tmpw8vixqyx/good'] exit2 empty stdout
ok 78. bad args ['--max-lines', '-1', '--diff', '/tmp/tmpw8vixqyx/good'] exit2 empty stdout
ok 79. bad args ['--max-lines', 'abc', '--diff', '/tmp/tmpw8vixqyx/good'] exit2 empty stdout
ok 80. bad args ['--max-lines', '2.5', '--diff', '/tmp/tmpw8vixqyx/good'] exit2 empty stdout
ok 81. bad args ['--max-lines', '0', '--json', '/tmp/tmpw8vixqyx/good'] exit2 empty stdout
ok 82. bad args ['--max-lines', 'x', '--quiet', '--json', '--run-self-tests', '--diff', '/tmp/tmpw8vixqyx/good'] exit2 empty stdout
all checks passed
~~~
