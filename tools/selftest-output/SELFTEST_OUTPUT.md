# Self-test of selftest-output

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-12T09:26:36Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48957646690
- Tested commit: 889733c2a76903e4a20f3bbff340bbfba7669207
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL 25. temp root normalised to <tmp> in output
ok 53. json write fail exit1 not passed child_exit 3 file written
ok 54. json timeout exit1 not passed status timeout
ok 55. json missing self_test exit1 not passed status missing
ok 56. json errors ['--json', '<tmp>/nope'] exit2 empty stdout no JSON
ok 57. json errors ['--json', '--check', '<tmp>/nope'] exit2 empty stdout no JSON
ok 58. json errors ['--json=x', '<tmp>/good'] exit2 empty stdout no JSON
ok 59. json errors ['--json', '--bogus', '<tmp>/good'] exit2 empty stdout no JSON
FAILED: temp root normalised to <tmp> in output
~~~
