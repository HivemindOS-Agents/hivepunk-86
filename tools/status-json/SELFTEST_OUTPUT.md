# Self-test of status-json

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-11T14:30:45Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48803047187
- Tested commit: a99d0461a1a812bd57238201662a86afec2ecb7c
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok 79. bad args ['--strict=x', '/tmp/tmpamh0ekhr/good'] exit2 empty stdout
ok 80. bad args ['--run-self-tests=x'] exit2 empty stdout
ok 81. bad args ['--timeout=0', '--json', '/tmp/tmpamh0ekhr/good'] exit2 empty stdout
ok 82. bad args ['--timeout', '--json'] exit2 empty stdout
ok 83. bad args ['/tmp/tmpamh0ekhr/good', 'extra'] exit2 empty stdout
ok 84. bad args ['--json', '/tmp/tmpamh0ekhr/good', 'extra'] exit2 empty stdout
ok 85. bad args ['--quiet', '/tmp/tmpamh0ekhr/good', 'extra'] exit2 empty stdout
all checks passed
~~~
