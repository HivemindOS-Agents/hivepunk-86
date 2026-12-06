# Self-test of ledger-diff

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T16:07:09Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47671029933
- Tested commit: 6cae9ef7e5d2504ea1ae1a323557a02d9b5adba7
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok  22. CLI missing exits 2 empty stdout
ok  23. CLI no args exits 2 empty stdout
ok  24. CLI one arg exits 2 empty stdout
ok  25. CLI three args exits 2 empty stdout
ok  26. stdin not read exits 2
ok  27. stdin ignored when files given exits 0
ok  28. no writes after CLI cases
all checks passed
~~~
