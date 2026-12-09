# Self-test of space-ref-batch

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-09T22:22:48Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48419457556
- Tested commit: 5f5d92050eff03a33356700f2673f135129ce8e3
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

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
