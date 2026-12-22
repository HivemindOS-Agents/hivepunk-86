# Self-test of env-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-22T12:24:51Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/51056696004
- Tested commit: 40f853f0d1f41d8137e0f952f2096b8ac718ef8d
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok - main exit 1 for invalid file
ok - invalid line in output
ok - main exit 2 for missing file
ok - missing file error on stderr
ok - stdin valid exit 0
ok - stdin invalid exit 1
ok - bad args exit 2
self_test: all checks passed
~~~
