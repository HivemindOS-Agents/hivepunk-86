# Self-test of tsv-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-22T13:34:33Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/51070747878
- Tested commit: c3954329a42d0980a95e99fbbf8bdbab71aea83d
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 83, in main
    check("3 rows" not in out and "2 rows" in out and "3 columns" in out, "main valid summary")
    ~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "[redacted]", line 22, in check
    raise AssertionError(label)
AssertionError: main valid summary
~~~
