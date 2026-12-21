# Self-test of jsonl-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-21T06:16:02Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50741438672
- Tested commit: eb6f2cf1a19098e93e80d662438beec28a4069fe
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL lib trailing newline no extra line :: {'lines': 2, 'valid': 1, 'blank': 1, 'invalid': 1, 'ok': False}
PASS cli bad flag exit2
PASS cli directory exit2
PASS cli json exit1 shape
PASS cli json one line
PASS cli json bad detail
PASS cli json exit0 ok
PASS main returns 0
32/33 checks passed
~~~
