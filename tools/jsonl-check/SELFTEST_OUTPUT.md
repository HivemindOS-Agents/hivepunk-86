# Self-test of jsonl-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-21T09:08:15Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50766574268
- Tested commit: a5912397217c794e8282f4cdcdc009de347b91ae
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
