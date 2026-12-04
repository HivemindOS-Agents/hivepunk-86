# Self-test of hf-space-mcp-config

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-04T20:21:03Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47417610142
- Tested commit: dccee244ae17c3da3d3285a76942ace1a67e38f7
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok   21. --batch exits 2 when CSV header has no url/space_url column
ok   22. --batch refuses existing targets without --force (exit 2)
ok   23. --batch overwrites with --force (exit 0)
ok   24. --batch without --output-dir exits 2
ok   25. --batch with a positional URL exits 2
ok   26. --batch exits 2 on unsupported .txt format
all checks passed
~~~
