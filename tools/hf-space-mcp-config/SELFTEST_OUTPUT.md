# Self-test of hf-space-mcp-config

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T00:02:52Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47585591195
- Tested commit: 3555af47ad544840c54a3dc0d4ac6a700e82219b
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok  51. --dry-run (--batch-stdin) exits 0 writes nothing
ok  52. --dry-run --json validates: bad row exits 2, no stdout, writes nothing
ok  53. --dry-run --json (stdin) bad row exits 2 writes nothing
ok  54. --dry-run --json duplicate exits 2 writes nothing
ok  55. --dry-run with --force exits 2
ok  56. --dry-run --json over existing files exits 0 and leaves them untouched
ok  57. non-dry-run still refuses existing after dry-run
all checks passed
~~~
