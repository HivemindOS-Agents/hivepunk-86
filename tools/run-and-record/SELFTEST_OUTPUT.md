# Self-test of run-and-record

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T07:00:45Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48006899440
- Tested commit: db334886fa9e3c932e057aa364b8bc80964313d4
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
