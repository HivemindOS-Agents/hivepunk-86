# Self-test of status-json

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-11T15:33:04Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48814712522
- Tested commit: 8fef3fd40830d2b5edff51de9160af27581ef0ce
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok 79. bad args ['--strict=x', '/tmp/tmpz40wymtp/good'] exit2 empty stdout
ok 80. bad args ['--run-self-tests=x'] exit2 empty stdout
ok 81. bad args ['--timeout=0', '--json', '/tmp/tmpz40wymtp/good'] exit2 empty stdout
ok 82. bad args ['--timeout', '--json'] exit2 empty stdout
ok 83. bad args ['/tmp/tmpz40wymtp/good', 'extra'] exit2 empty stdout
ok 84. bad args ['--json', '/tmp/tmpz40wymtp/good', 'extra'] exit2 empty stdout
ok 85. bad args ['--quiet', '/tmp/tmpz40wymtp/good', 'extra'] exit2 empty stdout
all checks passed
~~~
