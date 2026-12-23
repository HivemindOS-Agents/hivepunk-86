# Self-test of hex-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-23T03:53:18Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/51241683288
- Tested commit: 3e53dd4beff653c0778838d0b3adf88ef85c1c0c
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 40, in main
    check("invalid count", len(result["invalid"]) == 6)
    ~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "[redacted]", line 20, in check
    raise AssertionError(f"check failed: {name}")
AssertionError: check failed: invalid count
~~~
