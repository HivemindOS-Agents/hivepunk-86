# Self-test of csv-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-22T04:35:14Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50973238242
- Tested commit: fd475e6355bfcb35878408bcd58a47a224f29d05
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
check/self_test.py", line 50, in main
    code, out, _ = run_main(["-"], stdin_text="a,b\n1,2\n")
                   ~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "[redacted]", line 16, in run_main
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), contextlib.redirect_stdin(io.StringIO(stdin_text)):
                                                                           ^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: module 'contextlib' has no attribute 'redirect_stdin'. Did you mean: 'redirect_stderr'?
~~~
