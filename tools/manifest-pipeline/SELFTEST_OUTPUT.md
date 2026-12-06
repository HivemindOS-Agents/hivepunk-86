# Self-test of manifest-pipeline

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T06:44:56Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47619426711
- Tested commit: 1df6e572ed5bfb6f1a7176508cc4af69d1758ef7
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok  29. CLI empty exits 2 empty stdout
ok  30. CLI missing exits 2 empty stdout
ok  31. CLI no args exits 2 empty stdout
ok  32. CLI two args exits 2 empty stdout
ok  33. stdin not read: no args + stdin exits 2
ok  34. stdin ignored when file given
ok  35. no writes after all CLI cases
all checks passed
~~~
