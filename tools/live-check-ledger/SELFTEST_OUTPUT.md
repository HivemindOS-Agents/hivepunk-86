# Self-test of live-check-ledger

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-06T10:54:15Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47640882455
- Tested commit: 1100c9a9e60aba3be155f1c77fd43afd4e44765f
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
    raise JSONDecodeError("Extra data", s, end)
json.decoder.JSONDecodeError: Extra data: line 1 column 72 (char 71)
Traceback (most recent call last):
                           ~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "[redacted]", line 124, in run_ledger
    return summarize(parse_ledger_text(text))
                     ~~^^^^^^
  File "[redacted]", line 96, in parse_ledger_text
    raise ValueError("line %d: invalid JSON: %s" % (lineno, exc))
ValueError: line 1: invalid JSON: Extra data: line 1 column 72 (char 71)
~~~
