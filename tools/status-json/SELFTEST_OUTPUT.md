# Self-test of status-json

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-11T10:50:09Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48767363141
- Tested commit: 62d75ce90d3cd38b36d3db692f65933465d2cd2b
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok 48. bad args ['--json=x'] exit2 empty stdout
ok 49. bad args ['--strict=x', '/tmp/tmpgzlw_u7r/good'] exit2 empty stdout
ok 50. bad args ['--run-self-tests=x'] exit2 empty stdout
ok 51. bad args ['--timeout=0', '--json', '/tmp/tmpgzlw_u7r/good'] exit2 empty stdout
ok 52. bad args ['--timeout', '--json'] exit2 empty stdout
ok 53. bad args ['/tmp/tmpgzlw_u7r/good', 'extra'] exit2 empty stdout
ok 54. bad args ['--json', '/tmp/tmpgzlw_u7r/good', 'extra'] exit2 empty stdout
all checks passed
~~~
