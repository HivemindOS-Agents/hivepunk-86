# Self-test of check-output-to-ledger

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T15:05:23Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47664714287
- Tested commit: d0e87ee94be6ff5705f96b0222cf29db482f9708
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok  32. CLI empty file exits 2 empty stdout
ok  33. CLI missing exits 2 empty stdout
ok  34. CLI no args exits 2 empty stdout
ok  35. CLI two args exits 2 empty stdout
ok  36. stdin not read exits 2
ok  37. stdin ignored when file given exits 0
ok  38. no writes after CLI cases
all checks passed
~~~
