# Self-test of run-and-record

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-09T13:12:05Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48309571099
- Tested commit: 6db0f432b1a456ca107ad4dd8f84afc186e98338
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok 25. parse rejects missing value
ok 26. ledger round-trip
ok 27. CLI success prints record
ok 28. CLI propagates exit code
ok 29. CLI usage error exits 2 empty stdout
ok 30. CLI stdin not read as command
ok 31. no writes in tool folder after CLI cases
all checks passed
~~~
