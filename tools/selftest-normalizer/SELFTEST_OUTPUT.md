# Self-test of selftest-normalizer

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-12T12:53:34Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48976544481
- Tested commit: 86b14cf74641dad0ccb4bb9401524aabe1a1386d
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL 10. normalize generic tmp prefix
FAIL 11. normalize idempotent
FAIL 20. run_folder pass output temp-normalised
FAIL 21. render of real pass exact
ok 26. cli --check fresh exit0 silent (reproducible despite temp path)
FAIL 27. cli second write byte-identical
ok 28. json check fresh
ok 29. cli --check stale exit1 untouched
ok 30. json write fail exit1 child3
ok 31. cli missing folder exit2 empty stdout
ok 32. json bad arg exit2 empty stdout
FAILED: normalize generic tmp prefix, normalize idempotent, run_folder pass output temp-normalised, render of real pass exact, cli write pass exact deterministic file+stdout, cli second write byte-ide
~~~
