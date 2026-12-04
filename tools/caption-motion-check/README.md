# caption-motion-check

opportunity: opp-86-140
ask: https://huggingface.co/datasets/bones-studio/seed/discussions/10

Opp-86-140: compares flagged English caption text against BVH motion
labels for BONES-SEED v004 clips and writes a mismatch report.

## Use

~~~
python3 caption_motion_check.py INPUT.csv OUTPUT.md
python3 caption_motion_check.py INPUT.csv OUTPUT.md --keywords KEYWORDS.json
~~~

Input CSV must have header columns `clip_id,caption,motion_label`
(optional `flagged` column is accepted). Output markdown report counts
MISMATCH / MATCH / UNKNOWN and lists every clip with its reason.
A mismatch is a caption-only or label-only motion category
(walk, run, jump, dance, sit, wave, fall, turn, climb, bend by default);
unknown means no known category was found on one side.

Bundled sample: `sample_clips.csv` (10 synthetic clips, not real
BONES-SEED data). Example:

~~~
python3 caption_motion_check.py sample_clips.csv report.md
~~~

## Test

~~~
python3 self_test.py; echo EXIT=$?
~~~

## What is untested / could not be confirmed

- The real BONES-SEED v004 metadata and Hugging Face discussion #10
  were not accessed in this offline step; the actual flagged clip list,
  caption wording, and BVH label vocabulary are unconfirmed. The
  default keyword map is a small hand-written starting point - supply
  `--keywords` with the real label vocabulary before trusting results
  on real data.
- Sample clips are synthetic. Multi-category captions/labels,
  negations ("not walking"), and non-English text are not handled
  specially (negation will be reported as a category match risk).
- No network access is used; nothing in the CSV is executed.
