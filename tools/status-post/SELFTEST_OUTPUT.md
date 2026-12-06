# Self-test of status-post

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T08:49:39Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47629855643
- Tested commit: 655f6cb6a7051a5b103501e4c093c59fe9f88b87
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok  15. check_post rejects published claim
ok  16. check_post rejects missing run-and-record
ok  17. check_post rejects missing link
ok  18. post.txt matches POST
ok  19. CLI prints post exits 0
ok  20. CLI --check exits 0 empty stdout
ok  21. CLI bad arg exits 2 empty stdout
all checks passed
~~~
