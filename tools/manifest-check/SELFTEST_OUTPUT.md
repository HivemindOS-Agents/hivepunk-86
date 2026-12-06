# Self-test of manifest-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T02:37:39Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47599164719
- Tested commit: 3113a74a667e9f598bb85a29aee2fb2caedc0187
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok  36. CLI malformed JSON exits 2
ok  37. CLI missing file exits 2
ok  38. CLI no args exits 2
ok  39. CLI two file args exits 2
ok  40. CLI never reads stdin (no args + stdin still exits 2)
ok  41. CLI ignores stdin when file given
ok  42. CLI unknown flag treated as missing file exits 2
all checks passed
~~~
