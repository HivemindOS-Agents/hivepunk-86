# Self-test of harness-submission-entry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-04T14:39:38Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47356219132
- Tested commit: ff1b28d20acdeb6b776115917ae1f47c76b5418d
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok   24. --batch exits 2 on a bad-URL row and writes nothing (incl. the good row)
ok   25. --batch exits 2 on malformed JSONL and writes nothing
ok   26. --batch exits 2 on a CSV row missing url and writes nothing
ok   27. --batch refuses existing targets without --force (exit 2)
ok   28. --batch overwrites with --force (exit 0)
ok   29. --batch without --output-dir exits 2
all checks passed
~~~
