# Self-test of status-note

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-11T04:02:49Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48710233595
- Tested commit: 20ab6498d1dd1ed9bb184affa4a9480f735a3551
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
ok 16. library bad timeout ValueError
FAIL 25. CLI run empty tree exit1
FAIL 26. CLI strict empty tree exit0
ok 37. bad args ['/tmp/tmp2kp6zy4c/no-such-root'] exit2 empty stdout
ok 38. bad args ['/tmp/tmp2kp6zy4c/no-such-root', '--run-self-tests'] exit2 empty stdout
ok 39. parse defaults
ok 40. parse strict
ok 41. parse run+timeout
ok 42. parse root
ok 43. default root is parent tools dir
FAILED: CLI run empty tree exit1, CLI strict empty tree exit0
~~~
