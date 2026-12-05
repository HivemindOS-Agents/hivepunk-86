# Self-test of hf-space-mcp-config

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-05T02:04:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47465276928
- Tested commit: 5339e7d0c203c823ec431cceeab2f1ab19d1ed4c
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok  48. --dry-run (--batch-stdin) exits 0 writes nothing
ok  49. --dry-run (--batch-stdin, no output-dir) exits 0
ok  50. --dry-run validates: bad row exits 2 writes nothing
ok  51. --dry-run (stdin) bad row exits 2 writes nothing
ok  52. --dry-run with --force exits 2
ok  53. --dry-run over existing files exits 0 and leaves them untouched
ok  54. non-dry-run still refuses existing after dry-run
all checks passed
~~~
