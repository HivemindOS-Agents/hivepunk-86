# Self-test of toml-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-22T06:16:21Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50988526635
- Tested commit: ee6018a13fb9d4a34e7737b306414f430eea9428
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok - main missing file exits 2
ok - --json valid file
ok - --json keys sorted
ok - stdin valid exits 0
ok - stdin invalid exits 1
ok - stdin --json valid
ok - bad args exit 2
toml-check self-test: all checks passed
~~~
