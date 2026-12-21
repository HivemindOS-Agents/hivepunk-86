# Self-test of space-ref-batch

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-21T00:07:47Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50698687466
- Tested commit: e87c2f6a0f74028c867633d2dfa12077fc3ef3b3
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
