# Self-test of harness-submission-entry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-04T11:31:51Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47325980801
- Tested commit: b6a3c7327a0a4e61154261f7aed1f5697d9a1da1
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok   14. check_entry_text accepts a generated entry
ok   15. --check on generated entry exits 0
ok   16. --check rejects a slug that does not match the name (exit 2)
ok   17. --check --json rejects a missing required field (exit 2, JSON errors)
ok   18. check_entry_text rejects a bad-scheme URL
ok   19. --check on a missing file exits 2
all checks passed
~~~
