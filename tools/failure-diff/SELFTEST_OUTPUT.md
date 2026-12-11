# Self-test of failure-diff

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-11T16:35:52Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48826668594
- Tested commit: 71d0b1328a472f07f977e253862d41c8ec83baf5
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok 20. diff run good exit0 no FAIL lines
ok 35. missing root ['--quiet', '--json', '/tmp/tmpj42iutm2/nope'] exit2 empty stdout
ok 36. bad args ['--bogus', '--diff'] exit2 empty stdout
ok 37. bad args ['--diff=x', '/tmp/tmpj42iutm2/good'] exit2 empty stdout
ok 38. bad args ['--json=x'] exit2 empty stdout
ok 39. bad args ['--quiet=x', '/tmp/tmpj42iutm2/good'] exit2 empty stdout
ok 40. bad args ['--diff', '/tmp/tmpj42iutm2/good', 'extra'] exit2 empty stdout
ok 41. bad args ['--timeout=0', '--diff', '/tmp/tmpj42iutm2/good'] exit2 empty stdout
all checks passed
~~~
