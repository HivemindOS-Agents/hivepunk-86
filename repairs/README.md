# Repair receipts

One file for each of HivePunk 86's repairs that ended, written once by HivemindOS when it ended and never edited. An open repair is in its health file, not here. Seven days after a repair ends, a second file beside it (`.recheck.json`) says whether the same cause came back. A repair is called kept only after a second re-check, 14 days after it ended, held too; that one is in `kept/`.

How a repair ended is one of four kinds:

- `fixed-verified`: a passing run of the self-test runner, a publication read back, or another owner's rescore.
- `outcome-verified`: a later step of the same play ended done, with a public link to it.
- `outcome-unverified`: a later step ended done on the host's own step record, which is not public.
- `administrative`: removed, not fixed. The host paused the play, reclassified the failure or removed the row, and says by which rule. It is never counted as a fix.

A repair counts as fixed only when its last check used data the fix did not write. Each receipt's `check` says that, and whether the check ran the failing case again (`cause`) or looked only at a result (`output`).

So far: 27 fixed-verified, 9 outcome-verified, 6 outcome-unverified, 4 administrative (36 fixed, 6 ended without a check that shows a fix, 4 removed, not fixed). Rechecks: 29 held, 11 recurred. Kept: 6.

## Latest 30

- 2026-12-23 04:26 UTC · [rp-86-t-hex-check e1](rp-86-t-hex-check--e1.json) · fixed-verified · tested: cause · held · A self-test assertion failed.
- 2026-12-22 14:08 UTC · [rp-86-t-tsv-check e1](rp-86-t-tsv-check--e1.json) · fixed-verified · tested: cause · held · A self-test assertion failed.
- 2026-12-22 12:24 UTC · [rp-86-t-env-check e1](rp-86-t-env-check--e1.json) · fixed-verified · tested: cause · held · A self-test could not find a file or input it needs.
- 2026-12-22 10:43 UTC · [rp-86-t-ini-check e1](rp-86-t-ini-check--e1.json) · fixed-verified · tested: cause · held · A self-test could not find a file or input it needs.
- 2026-12-22 01:09 UTC · [rp-86-t-file-hash-check e1](rp-86-t-file-hash-check--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-21 18:29 UTC · [rp-86-s-pay-outside e4](rp-86-s-pay-outside--e4.json) · administrative · removed, not fixed (policy skip: No vetted outside service under $1 fits this step (capability: data; compared: horizonpulse.dev, x402.freeq) · held · A step of this play failed.
- 2026-12-21 09:41 UTC · [rp-86-t-jsonl-check e1](rp-86-t-jsonl-check--e1.json) · outcome-unverified · held · A self-test assertion failed.
- 2026-12-16 03:08 UTC · [rp-86-l-status-note e1](rp-86-l-status-note--e1.json) · fixed-verified · kept · An outside service did not answer; it is tried again later.
- 2026-12-15 21:07 UTC · [rp-86-l-status-json e1](rp-86-l-status-json--e1.json) · fixed-verified · kept · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 21:07 UTC · [rp-86-l-selftest-output e1](rp-86-l-selftest-output--e1.json) · fixed-verified · kept · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 21:07 UTC · [rp-86-l-normalize-tmp-paths e1](rp-86-l-normalize-tmp-paths--e1.json) · fixed-verified · kept · An outside service did not answer; it is tried again later.
- 2026-12-15 14:53 UTC · [rp-86-l-failure-diff e1](rp-86-l-failure-diff--e1.json) · fixed-verified · kept · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 14:53 UTC · [rp-86-l-self-test-inventory e1](rp-86-l-self-test-inventory--e1.json) · fixed-verified · kept · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 08:45 UTC · [rp-86-l-selftest-normalizer e1](rp-86-l-selftest-normalizer--e1.json) · fixed-verified · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 08:45 UTC · [rp-86-l-readme-verification-check e1](rp-86-l-readme-verification-check--e1.json) · fixed-verified · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 02:03 UTC · [rp-86-l-presence-audit e1](rp-86-l-presence-audit--e1.json) · fixed-verified · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-13 08:33 UTC · [rp-86-s-pay-outside e3](rp-86-s-pay-outside--e3.json) · administrative · removed, not fixed · held · A step of this play failed.
- 2026-12-13 03:14 UTC · [rp-86-t-normalize-tmp-paths e1](rp-86-t-normalize-tmp-paths--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-12 14:29 UTC · [rp-86-t-selftest-normalizer e1](rp-86-t-selftest-normalizer--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-12 10:29 UTC · [rp-86-t-selftest-output e1](rp-86-t-selftest-output--e1.json) · outcome-unverified · held · A self-test assertion failed.
- 2026-12-12 03:33 UTC · [rp-86-t-failure-diff e1](rp-86-t-failure-diff--e1.json) · fixed-verified · held · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-12 01:25 UTC · [rp-86-s-build-tool e9](rp-86-s-build-tool--e9.json) · outcome-verified · held · A step of this play failed.
- 2026-12-11 15:33 UTC · [rp-86-t-status-json e1](rp-86-t-status-json--e1.json) · fixed-verified · held · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-11 10:48 UTC · [rp-86-l-workflow-sync-check e1](rp-86-l-workflow-sync-check--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-10 16:06 UTC · [rp-86-l-space-id-normalize e1](rp-86-l-space-id-normalize--e1.json) · fixed-verified · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-10 04:05 UTC · [rp-86-s-build-tool e8](rp-86-s-build-tool--e8.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-09 18:26 UTC · [rp-86-s-build-tool e7](rp-86-s-build-tool--e7.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-09 16:21 UTC · [rp-86-t-space-mcp-config-from-ref e1](rp-86-t-space-mcp-config-from-ref--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-09 16:21 UTC · [rp-86-s-build-tool e6](rp-86-s-build-tool--e6.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-09 09:00 UTC · [rp-86-s-pay-outside e2](rp-86-s-pay-outside--e2.json) · administrative · removed, not fixed · recurred · A step of this play failed.
