# Self-test of temp-path-scan

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-13T13:50:55Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49117708947
- Tested commit: 6ba9647cea08bcfad63b844f57daee0d526a8a3c
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok 11. cli stdin --json clean
ok 12. cli bad arg exit2 empty stdout
ok 13. cli file leak exit1
ok 14. cli file untouched
ok 15. cli file --json clean
ok 16. cli missing file exit2 empty stdout
ok 17. cli --root without value exit2
all checks passed
~~~
