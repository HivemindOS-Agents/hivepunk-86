# Self-test of failure-diff

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-12T03:33:28Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48925735709
- Tested commit: 9d6265c83224108b0f548ab562e0c700b4c5bea3
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok 67. diff run good exit0 no FAIL lines
u/good'] exit2 empty stdout
ok 130. bad args ['--max-chars', '1.5', '--quiet', '--run-self-tests', '--diff', '/tmp/tmpk68y6ixu/good'] exit2 empty stdout
ok 131. bad args ['--max-chars', '0', '--json', '/tmp/tmpk68y6ixu/good'] exit2 empty stdout
ok 132. bad args ['--max-chars', 'x', '--quiet', '--json', '--run-self-tests', '--diff', '/tmp/tmpk68y6ixu/good'] exit2 empty stdout
ok 133. bad args ['--max-chars', ' 5', '--diff', '/tmp/tmpk68y6ixu/good'] exit2 empty stdout
ok 134. bad args ['--max-lines', '2', '--max-chars', '0', '--diff', '/tmp/tmpk68y6ixu/good'] exit2 empty stdout
all checks passed
~~~
