# Self-test of normalize-tmp-paths

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-13T07:30:04Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49082073440
- Tested commit: 8c9f5b461c03c4b78d557e7de1929d06f22fda72
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok 16. realpath root via real spelling
ok 17. realpath gettempdir candidate expands
ok 18. cli file --check dirty untouched
ok 19. cli file --write
ok 20. cli file --json --check clean
ok 21. cli missing file exit2 empty stdout
ok 22. cli --write without file exit2
all checks passed
~~~
