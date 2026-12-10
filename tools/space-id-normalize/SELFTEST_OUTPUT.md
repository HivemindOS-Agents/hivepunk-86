# Self-test of space-id-normalize

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-10T11:27:31Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48535490804
- Tested commit: 81743c9f9052a0b38502bf59533c6b2c3d0313cd
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL 60. CLI components exact exit0
ok 66. CLI bad flag exit2 empty stdout
ok 67. CLI empty arg exit2 empty stdout
ok 68. CLI whitespace arg exit2 empty stdout
ok 69. CLI one bad among good exit2 empty stdout
ok 70. CLI unicode arg exit2 empty stdout
ok 71. CLI overlong arg exit2 empty stdout
ok 72. CLI --space-id=value exit2 empty stdout
FAILED: CLI components exact exit0
~~~
