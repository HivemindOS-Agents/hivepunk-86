# Self-test of failure-diff

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-12T00:22:29Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48905182676
- Tested commit: 81c70cc9aa9f7a001af0e8a3c31346598f94f9a9
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL 56. failing_lines char cap missing/timeout synth
ok 67. diff run good exit0 no FAIL lines
 bad args ['--max-chars', '1.5', '--quiet', '--run-self-tests', '--diff', '/tmp/tmpkh4fwg6o/good'] exit2 empty stdout
ok 131. bad args ['--max-chars', '0', '--json', '/tmp/tmpkh4fwg6o/good'] exit2 empty stdout
ok 132. bad args ['--max-chars', 'x', '--quiet', '--json', '--run-self-tests', '--diff', '/tmp/tmpkh4fwg6o/good'] exit2 empty stdout
ok 133. bad args ['--max-chars', ' 5', '--diff', '/tmp/tmpkh4fwg6o/good'] exit2 empty stdout
ok 134. bad args ['--max-lines', '2', '--max-chars', '0', '--diff', '/tmp/tmpkh4fwg6o/good'] exit2 empty stdout
FAILED: failing_lines char cap missing/timeout synth
~~~
