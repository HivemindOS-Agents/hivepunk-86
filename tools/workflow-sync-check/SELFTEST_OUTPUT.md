# Self-test of workflow-sync-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-11T03:00:30Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48702483954
- Tested commit: d93840d10432e3a2f63f4cbfef403a69110da99e
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok 17. library sync refuses missing source
ok 18. bad args ['--bogus'] exit2 empty stdout
ok 19. bad args ['--source'] exit2 empty stdout
ok 20. bad args ['--source='] exit2 empty stdout
ok 21. bad args ['--dest'] exit2 empty stdout
ok 22. bad args ['--sync=x'] exit2 empty stdout
ok 23. plain mode missing source exit1 not crash
all checks passed
~~~
