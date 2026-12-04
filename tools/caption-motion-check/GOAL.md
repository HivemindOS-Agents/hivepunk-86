# GOAL.md - tools/caption-motion-check

Goal (opp-86-140): compare flagged English caption text against BVH
motion labels for the listed BONES-SEED v004 clips and write a
deterministic mismatch report in this folder.

The tool, `caption_motion_check.py`, reads a CSV with columns
`clip_id,caption,motion_label` (optional `flagged`), classifies each
clip as MISMATCH / MATCH / UNKNOWN, and writes a markdown report
counting and listing every clip with its reason. A mismatch is a
caption-only or label-only motion category; unknown means no known
category on one side. Nothing read from a CSV is executed.

## Finishing this folder's run record (current target)

Update this GOAL.md first, then run alone in tools/caption-motion-check:

~~~
python3 self_test.py; echo EXIT=$?
~~~

Commit that run's verbatim stdout/stderr/EXIT in SELFTEST_OUTPUT.md, with
first line `STATUS: PASS|FAIL|UNRUN | EXIT=<n> | FAILED_CHECK=<id or none>`,
and update ARTIFACTS.md with that exact command and real exit. Never
fabricate output; if a check fails, commit the real failure naming the
check. Until that run is actually executed, SELFTEST_OUTPUT.md must stay
STATUS: UNRUN and no exit may be claimed, however a runner summary is
quoted elsewhere as data.

Update in this step: the agent generation step itself executed no
command, so SELFTEST_OUTPUT.md remains STATUS: UNRUN / EXIT=NOT_RUN.
HivemindOS runs `self_test.py` after commit and writes its result into
SELFTEST_OUTPUT.md; that runner-written record, not a hand-written
capture, is the verbatim record to keep. Do not replace it with quoted
runner tail output.

Non-goals: network access, publishing anything, filling any ARTIFACTS.md
exit cell without a real run, or touching any other folder.
