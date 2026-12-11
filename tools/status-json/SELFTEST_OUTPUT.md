# Self-test of status-json

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-11T11:52:53Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48777094127
- Tested commit: 77c11e22107bee625d4b2285100699c83ff79337
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL 57. quiet json scan mixed exit1 parse
ok 77. bad args ['--strict=x', '/tmp/tmp28dfmkn8/good'] exit2 empty stdout
ok 78. bad args ['--run-self-tests=x'] exit2 empty stdout
ok 79. bad args ['--timeout=0', '--json', '/tmp/tmp28dfmkn8/good'] exit2 empty stdout
ok 80. bad args ['--timeout', '--json'] exit2 empty stdout
ok 81. bad args ['/tmp/tmp28dfmkn8/good', 'extra'] exit2 empty stdout
ok 82. bad args ['--json', '/tmp/tmp28dfmkn8/good', 'extra'] exit2 empty stdout
ok 83. bad args ['--quiet', '/tmp/tmp28dfmkn8/good', 'extra'] exit2 empty stdout
FAILED: quiet json scan mixed exit1 parse
~~~
