# Self-test of presence-audit

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-10T05:06:46Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48476976740
- Tested commit: f50184d7615a014cae066379b08255c6628b6347
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok 6. CLI equals json.dumps sorted
ok 7. empty root library []
ok 8. empty root CLI [] exit0
ok 9. missing root CLI exit2 empty stdout
ok 10. file-as-root CLI exit2 empty stdout
ok 11. bad arg CLI exit2 empty stdout
ok 12. default root is parent tools dir
all checks passed
~~~
