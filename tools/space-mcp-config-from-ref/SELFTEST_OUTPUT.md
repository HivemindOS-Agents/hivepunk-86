# Self-test of space-mcp-config-from-ref

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T15:18:49Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48334612333
- Tested commit: 174b349308684cf9f7d8af1fdcbedeeffd85b8ee
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL 53. validate positive streamable
FAIL 57. validate positive multi
FAIL 80. CLI validate mismatch exit2
FAIL 81. CLI validate good exit0
ok 83. CLI validate bad JSON exit2
ok 84. CLI validate missing exit2
ok 85. CLI validate stdin not read
ok 86. CLI validate no value exit2 envelope
ok 87. CLI validate+ref exit2
ok 88. CLI validate+transport exit2
ok 89. CLI validate sample exit0
FAILED: validate positive streamable, validate positive multi, CLI validate mismatch exit2, CLI validate good exit0
~~~
