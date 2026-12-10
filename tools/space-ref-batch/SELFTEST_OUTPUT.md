# Self-test of space-ref-batch

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-10T00:27:16Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48439818147
- Tested commit: a8b794169cbd96bacd625ae9e098d84737411e5b
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok 107. CLI dedupe streamable-http
ok 108. CLI no-dedupe default streamable-http
ok 109. CLI dedupe sse
ok 110. CLI no-dedupe default sse
ok 111. CLI dedupe all-valid exit0 streamable-http
ok 112. CLI dedupe all-valid exit0 sse
ok 113. CLI dedupe=value exit2
all checks passed
~~~
