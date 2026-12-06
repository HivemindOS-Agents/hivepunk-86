# Self-test of live-check-ledger

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-06T17:09:28Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47677352528
- Tested commit: 294bc7d1f8ab9dd1d2c377ce074d8ce339814a32
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
ok   6. summary rejected bad code
ok   7. summary rejected ftp
ok   8. summary rejected malformed
Traceback (most recent call last):
  File "[redacted]", line 49, in <module>
    merged = mg.run_merge(LEDGER, OTHER) if hasattr(mg, "run_merge") else None
             ~~^^^^^^^^^^^^^^^
TypeError: run_merge() takes 1 positional argument but 2 were given
~~~
