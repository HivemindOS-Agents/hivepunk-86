# Self-test of space-probe

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T01:17:46Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47961273529
- Tested commit: fe041675cf9acc2e483ec7e32e5b5c493efc1046
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check also passes the code from before the change, so it may have been loosened. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok 23. parse_args unknown flag
ok 24. parse_args bad timeout
ok 25. CLI invalid url exits 2 empty stdout
ok 26. CLI bad format exits 2 empty stdout
ok 27. CLI stdin not read as url
ok 28. no writes in tool folder after CLI cases
ok 29. ledger round-trip
all checks passed
~~~
