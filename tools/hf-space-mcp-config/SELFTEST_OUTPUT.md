# Self-test of hf-space-mcp-config

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-04T22:26:11Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47438051402
- Tested commit: bceedae2a030e12fcd6ea72f1da3a7273f2b57d9
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL 41. --dry-run (file) exits 0, prints plan, writes nothing hf_space_mcp_config: batch: row 1: malformed JSON (Expecting value: line 1 column 1 (char 0))
FAIL 42. --dry-run --json summary has dry_run/count/files hf_space_mcp_config: batch: row 1: malformed JSON (Expecting value: line 1 column 1 (char 0))
 column 1 (char 0))
ok  46. --dry-run validates: bad row exits 2 writes nothing
ok  47. --dry-run (stdin) bad row exits 2 writes nothing
ok  48. --dry-run with --force exits 2
FAIL 49. --dry-run over existing files exits 0 and leaves them untouched hf_space_mcp_config: batch: row 1: malformed JSON (Expecting value: line 1 column 1 (char 0))
ok  50. non-dry-run still refuses existing after dry-run
6 check(s) failed: --dry-run (file) exits 0, prints plan, writes nothing; --dry-run --json summary has dry_run/count/files; --dry-run without --output-dir works, output_dir null; --dry-run (--batch-st
~~~
