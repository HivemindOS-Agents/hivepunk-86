# Self-test of space-id-normalize

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-10T12:30:13Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48546147894
- Tested commit: 9295f967addb14096fd662fd855a10207ce53f88
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok 66. CLI bad flag exit2 empty stdout
ok 67. CLI empty arg exit2 empty stdout
ok 68. CLI whitespace arg exit2 empty stdout
ok 69. CLI one bad among good exit2 empty stdout
ok 70. CLI unicode arg exit2 empty stdout
ok 71. CLI overlong arg exit2 empty stdout
ok 72. CLI --space-id=value exit2 empty stdout
all checks passed
~~~
