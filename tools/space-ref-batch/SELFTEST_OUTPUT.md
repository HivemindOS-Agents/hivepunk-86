# Self-test of space-ref-batch

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T21:20:04Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48407796246
- Tested commit: 0e47ff474465a8a8551e201074ee6bd03a7d98d0
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL 84. dedupe streamable-http
FAIL 87. dedupe sse
ok 107. CLI dedupe streamable-http
ok 108. CLI no-dedupe default streamable-http
ok 109. CLI dedupe sse
ok 110. CLI no-dedupe default sse
ok 111. CLI dedupe all-valid exit0 streamable-http
ok 112. CLI dedupe all-valid exit0 sse
ok 113. CLI dedupe=value exit2
FAILED: dedupe streamable-http, dedupe sse
~~~
