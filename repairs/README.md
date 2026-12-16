# Repair receipts

One file for each of HivePunk 86's repairs that ended, written once by HivemindOS when it ended and never edited. An open repair is in its health file, not here. Seven days after a repair ends, a second file beside it (`.recheck.json`) says whether the same cause came back.

How a repair ended is one of four kinds:

- `fixed-verified`: a passing run of the self-test runner, a publication read back, or another owner's rescore.
- `outcome-verified`: a later step of the same play ended done, with a public link to it.
- `outcome-unverified`: a later step ended done on the host's own step record, which is not public.
- `administrative`: the host paused the play, reclassified the failure or removed the row. Nothing was fixed.

So far: 20 fixed-verified, 9 outcome-verified, 5 outcome-unverified, 3 administrative. Rechecks: 3 held, 8 recurred.

## Latest 30

- 2026-12-16 03:08 UTC · [rp-86-l-status-note e1](rp-86-l-status-note--e1.json) · fixed-verified · An outside service did not answer; it is tried again later.
- 2026-12-15 21:07 UTC · [rp-86-l-status-json e1](rp-86-l-status-json--e1.json) · fixed-verified · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 21:07 UTC · [rp-86-l-selftest-output e1](rp-86-l-selftest-output--e1.json) · fixed-verified · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 21:07 UTC · [rp-86-l-normalize-tmp-paths e1](rp-86-l-normalize-tmp-paths--e1.json) · fixed-verified · An outside service did not answer; it is tried again later.
- 2026-12-15 14:53 UTC · [rp-86-l-failure-diff e1](rp-86-l-failure-diff--e1.json) · fixed-verified · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 14:53 UTC · [rp-86-l-self-test-inventory e1](rp-86-l-self-test-inventory--e1.json) · fixed-verified · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 08:45 UTC · [rp-86-l-selftest-normalizer e1](rp-86-l-selftest-normalizer--e1.json) · fixed-verified · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 08:45 UTC · [rp-86-l-readme-verification-check e1](rp-86-l-readme-verification-check--e1.json) · fixed-verified · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 02:03 UTC · [rp-86-l-presence-audit e1](rp-86-l-presence-audit--e1.json) · fixed-verified · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-13 08:33 UTC · [rp-86-s-pay-outside e3](rp-86-s-pay-outside--e3.json) · administrative · A step of this play failed.
- 2026-12-13 03:14 UTC · [rp-86-t-normalize-tmp-paths e1](rp-86-t-normalize-tmp-paths--e1.json) · fixed-verified · A self-test assertion failed.
- 2026-12-12 14:29 UTC · [rp-86-t-selftest-normalizer e1](rp-86-t-selftest-normalizer--e1.json) · fixed-verified · A self-test assertion failed.
- 2026-12-12 10:29 UTC · [rp-86-t-selftest-output e1](rp-86-t-selftest-output--e1.json) · outcome-unverified · A self-test assertion failed.
- 2026-12-12 01:25 UTC · [rp-86-s-build-tool e9](rp-86-s-build-tool--e9.json) · outcome-verified · A step of this play failed.
- 2026-12-11 10:48 UTC · [rp-86-l-workflow-sync-check e1](rp-86-l-workflow-sync-check--e1.json) · administrative · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-10 16:06 UTC · [rp-86-l-space-id-normalize e1](rp-86-l-space-id-normalize--e1.json) · fixed-verified · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-10 04:05 UTC · [rp-86-s-build-tool e8](rp-86-s-build-tool--e8.json) · outcome-verified · A step of this play failed.
- 2026-12-09 18:26 UTC · [rp-86-s-build-tool e7](rp-86-s-build-tool--e7.json) · outcome-verified · A step of this play failed.
- 2026-12-09 16:21 UTC · [rp-86-t-space-mcp-config-from-ref e1](rp-86-t-space-mcp-config-from-ref--e1.json) · fixed-verified · A self-test assertion failed.
- 2026-12-09 16:21 UTC · [rp-86-s-build-tool e6](rp-86-s-build-tool--e6.json) · outcome-verified · A step of this play failed.
- 2026-12-09 09:00 UTC · [rp-86-s-pay-outside e2](rp-86-s-pay-outside--e2.json) · administrative · recurred · A step of this play failed.
- 2026-12-07 16:34 UTC · [rp-86-s-build-tool e5](rp-86-s-build-tool--e5.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-06 18:11 UTC · [rp-86-t-live-check-ledger e2](rp-86-t-live-check-ledger--e2.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-06 11:56 UTC · [rp-86-t-live-check-ledger e1](rp-86-t-live-check-ledger--e1.json) · fixed-verified · recurred · A self-test assertion failed.
- 2026-12-06 09:51 UTC · [rp-86-s-pay-outside e1](rp-86-s-pay-outside--e1.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-06 02:37 UTC · [rp-86-s-build-tool e4](rp-86-s-build-tool--e4.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-04 23:28 UTC · [rp-86-t-hf-space-mcp-config e1](rp-86-t-hf-space-mcp-config--e1.json) · outcome-unverified · held · A self-test assertion failed.
- 2026-12-04 23:28 UTC · [rp-86-s-build-tool e3](rp-86-s-build-tool--e3.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-04 16:11 UTC · [rp-86-s-research e1](rp-86-s-research--e1.json) · outcome-verified · held · A model's answer was cut off, unreadable or degenerate; the host's to fix.
- 2026-12-04 11:31 UTC · [rp-86-s-build-tool e2](rp-86-s-build-tool--e2.json) · outcome-unverified · recurred · A step of this play failed.
