# Self-test of hf-space-mcp-config

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-04T18:16:16Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47395866462
- Tested commit: 83969ddfe1dedb50c77f81ab266b3230f07e0571
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok   6b. entry has url/transport/space_id/space_url with derived hf.space MCP URL
ok   6c. subdomain slugifies '_' and '.' to '-'
ok   7. checklist mentions badge, endpoint, test call and untested note
ok   9. CLI --json exits 0 and prints only parseable config JSON
ok   10. CLI default prints config JSON then checklist
ok   11. build_config is deterministic
all checks passed
~~~
