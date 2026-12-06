# Self-test of space-urls-to-manifest

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T04:40:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47609343506
- Tested commit: ddacfb2ae733d7592710d93e9e593061b7a7f7d7
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok  38. CLI missing file exits 2 empty stdout
ok  39. CLI directory arg exits 2 empty stdout
ok  40. CLI no args exits 2 empty stdout
ok  41. CLI two args exits 2 empty stdout
ok  42. CLI never reads stdin (no args + stdin exits 2)
ok  43. CLI ignores stdin when file given
ok  44. CLI error cases write nothing
all checks passed
~~~
