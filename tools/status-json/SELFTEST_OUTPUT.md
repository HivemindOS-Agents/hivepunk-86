# Self-test of status-json

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-11T12:55:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48786882812
- Tested commit: 472edceada230857d29fae8bb6dd2232970bdaa9
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok 79. bad args ['--strict=x', '/tmp/tmpfp_csy5x/good'] exit2 empty stdout
ok 80. bad args ['--run-self-tests=x'] exit2 empty stdout
ok 81. bad args ['--timeout=0', '--json', '/tmp/tmpfp_csy5x/good'] exit2 empty stdout
ok 82. bad args ['--timeout', '--json'] exit2 empty stdout
ok 83. bad args ['/tmp/tmpfp_csy5x/good', 'extra'] exit2 empty stdout
ok 84. bad args ['--json', '/tmp/tmpfp_csy5x/good', 'extra'] exit2 empty stdout
ok 85. bad args ['--quiet', '/tmp/tmpfp_csy5x/good', 'extra'] exit2 empty stdout
all checks passed
~~~
