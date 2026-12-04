# Self-test of harness-submission-entry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-04T07:55:12Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47293059249
- Tested commit: b378c1ae5b93775869c377cb18c123cf92d5d768
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok   7. CLI refuses overwrite without --force (exit 2)
ok   8. CLI overwrites with --force (exit 0)
ok   9. --print outputs entry to stdout
ok   10. missing URL exits 2
ok   11. bad URL exits 2 and writes nothing
ok   12. markdown injection in name is escaped in table
all checks passed
~~~
