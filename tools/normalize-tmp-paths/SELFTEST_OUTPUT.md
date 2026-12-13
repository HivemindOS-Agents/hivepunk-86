# Self-test of normalize-tmp-paths

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T02:11:08Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49054971425
- Tested commit: 9d63eb51f9c011e427fb2cb36c00751c4d596da2
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL 3. mac var folders
FAIL 7. after-root collapse
FAIL 15. realpath root via symlink spelling
FAIL 16. realpath root via real spelling
ok 17. realpath gettempdir candidate expands
ok 18. cli file --check dirty untouched
ok 19. cli file --write
ok 20. cli file --json --check clean
ok 21. cli missing file exit2 empty stdout
ok 22. cli --write without file exit2
FAILED: mac var folders, after-root collapse, realpath root via symlink spelling, realpath root via real spelling
~~~
