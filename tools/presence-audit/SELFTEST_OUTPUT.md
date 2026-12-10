# Self-test of presence-audit

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-10T06:25:17Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48487150701
- Tested commit: f28da16c1a7b036d62e83d0d7149d447a1ffea11
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok 28. bad combo --summary=x exit2 empty stdout
ok 29. bad combo --strict=x exit2 empty stdout
ok 30. bad combo --summary --bogus exit2 empty stdout
ok 31. bad combo --self-test --summary exit2 empty stdout
ok 32. bad combo --self-test --strict exit2 empty stdout
ok 33. bad combo --self-test --root /tmp/tmp5w9sjp5m exit2 empty stdout
ok 34. default root is parent tools dir
all checks passed
~~~
