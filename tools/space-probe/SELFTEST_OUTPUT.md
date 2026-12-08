# Self-test of space-probe

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T00:45:24Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47956557038
- Tested commit: e3c74fe81be7246edfc4ad6bb1e73acd151b588a
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
ok 23. parse_args unknown flag
ok 24. parse_args bad timeout
ok 25. CLI invalid url exits 2 empty stdout
ok 26. CLI bad format exits 2 empty stdout
FAIL 27. CLI exits 2 without reading stdin as url-free probe skipped
ok 28. no writes in tool folder after CLI cases
ok 29. ledger round-trip
FAILED: CLI exits 2 without reading stdin as url-free probe skipped
~~~
