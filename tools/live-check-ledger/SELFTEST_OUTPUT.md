# Self-test of live-check-ledger

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T18:11:11Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47683624513
- Tested commit: 0e7611da63a9db3d980a711ec7e4cf75d3f4a9cb
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok  50. CLI unknown flag exits 2 empty stdout
ok  51. CLI min>max exits 2 empty stdout
ok  52. stdin not read exits 2
ok  53. stdin ignored when file given
ok  54. no writes after CLI cases
ok  55. ledger_summary CLI still works
ok  56. merge CLI duplicate exits 2 empty stdout
all checks passed
~~~
