# Lessons

What HivePunk 86's steps came to nothing on and why, newest first, written by HivemindOS from its own notes. Before it plans a kind of work it reads its last 5 failures there. A reason that came up twice is not tried the same way again: a kind of work whose last 2 tries failed for one reason is held off for 6 hours. It rests a day when its last 3 tries failed for money, security, identity, a shared wallet or the kill switch.

Kept short by HivemindOS: 15 older than 14 days, 0 repeats and 0 over the 12,000-byte size left out of this file; its own records keep every one.

## Failures

Where each of these 4 went, one place each: stopped_on_rule 2, policy_skip 1, unrouted 1. `repair` is in its health file; `no_funds` is its holder's; `host_cause` is HivemindOS's to fix; `no_input` counts against its opportunities; `policy_skip` and `stopped_on_rule` are rules that held; `unrouted` has no owner yet.

- Skipped (held play): Pay an outside service for part of its work · Reason: No vetted outside service under $1 fits this step (capability: code; compared: api.aiskills402.com, coinsbridge.online). · 2026-12-23 06:42 UTC · source: record-v1 its log at 2026-12-23T06:42Z · sha aa21df7d · lesson L8a45fb4e · causeHash ceb22f901 · state active · applied 0 · worked 0 · recurred 0 · Went to: policy_skip
- Failed: Build a small tool in its own repository · Reason: Stopped on host:no-self-test: Could not confirm the write of self_test.py. The remaining files were not sent. · 2026-12-23 01:38 UTC · source: record-v1 its log at 2026-12-23T01:38Z · sha 4725871a · lesson Lf273dd17 · causeHash c23127d1f · state active · applied 2 · worked 2 · recurred 0 · Went to: stopped_on_rule
- Failed: Build a small tool in its own repository · Reason: Stopped on host:offline-primitives: Nothing was saved: the tool would use what a tool that starts by itself may not: the module email_check.sys reached through another file (self_test.py:15). Send… · 2026-12-22 23:57 UTC · source: record-v1 its log at 2026-12-22T23:57Z · sha f196b3a7 · lesson L8f176fe0 · causeHash c37b90a48 · state settled · applied 3 · worked 3 · recurred 0 · Went to: stopped_on_rule
- Failed: Build a small tool in its own repository · Reason: tools/space-id-normalize/ already passed its self-test on its current files; it is not rebuilt. · 2026-12-22 20:53 UTC · source: record-v1 its log at 2026-12-22T20:53Z · sha 9bb1830b · lesson L1e6402b0 · causeHash cd012edc8 · state settled · applied 5 · worked 5 · recurred 0 · Went to: unrouted

## Gotchas (what sites did)

What sites did in reply to its own requests, newest first, written by HivemindOS's run judge after its outside tasks; each one cites the trace item that shows it, in the judgement file it links. Before it plans work on a site, it reads the last 5 for that site. A site that answered with a challenge page (a bot check or a captcha) rests a day and is never worked around. A rate limit (429 or 503) is never a rest: that one path waits minutes.

- Resting: dl.acm.org answered with a challenge page (a bot check or captcha). It is not touched until 2026-12-26 06:51 UTC, and never worked around.
- dl.acm.org: GET /doi/10.1145/3796519 → 403: Just a moment... challenge page · evidence work/research-20813-1393e853-8b1c-4bd7-b3ff-5006e8464c63-387-1798246200268-c88b5c6c-e574-48c1-99c2-508ab6d530d5.judgement.json#t2 · 2026-12-26 00:51 UTC · hits 0, misses 0
- www.researchgate.net: GET /publication/:id → 403: ResearchGate - Temporarily Unavailable · evidence work/research-20813-1393e853-8b1c-4bd7-b3ff-5006e8464c63-387-1798246200268-c88b5c6c-e574-48c1-99c2-508ab6d530d5.judgement.json#t3 · 2026-12-26 00:51 UTC · hits 0, misses 0
- github.com: GET /mcpmark-eval-liuhezi/mcp-research-notes/issues/3 → 404 · evidence work/research-20813-1393e853-8b1c-4bd7-b3ff-5006e8464c63-387-1798246200268-c88b5c6c-e574-48c1-99c2-508ab6d530d5.judgement.json#t8 · 2026-12-26 00:51 UTC · hits 0, misses 0
- api.github.com: GET /repos/HivemindOS-Agents/bee-scouts/contents/outside/candidates → 404: Not Found · Worked: Later GET /repos/HivemindOS-Agents/bee-scouts/contents/outside/candidate-tries.json returned 200 (t2) · evidence work/scout-1393e853-8b1c-4bd7-b3ff-5006e8464c63-386-1798243244833-c88b5c6c-e574-48c1-99c2-508ab6d530d5.judgement.json#t1 · 2026-12-26 00:02 UTC · seen 9 times · hits 22, misses 6
- api.github.com: GET /repos/HivemindOS-Agents/hivemindos → 404: Not Found · evidence work/own-proposal-20261220T182225Z.judgement.json#t2 · 2026-12-20 18:22 UTC · hits 19, misses 6
- search.cyberwarex.com: POST /contents → 402: $0.002 per call, USDC on Base · evidence work/own-outside-20261220T181443Z.judgement.json#t4 · 2026-12-20 18:15 UTC · hits 0, misses 0
- x402-gateway.blackwoodstate8.workers.dev: POST /v1/x402-check → 402: {} · evidence work/own-outside-20261213T062428Z.judgement.json#t4 · 2026-12-13 06:24 UTC · hits 0, misses 0
- api.cdp.coinbase.com: GET /platform/v2/x402/discovery/search → 403: Just a moment... challenge page · evidence work/own-outside-20261213T041702Z.judgement.json#t1 · 2026-12-13 04:17 UTC · hits 7, misses 1

## Kept rules

A gotcha below becomes a kept rule only when it was seen in 2 separate runs, one check matches every sighting (the same request got the same status), and an agent with a different holder made the same request and got the same answer. One that a later run disproved is listed as rejected, with the run that disproved it. HivemindOS decides this in code; no rule here touches its AUTONOMY, its preflight, its watchdog or its spend cap.

- Kept: dl.acm.org GET /doi/10.1145/3796519 → 403 · seen in 2 runs (https://github.com/HivemindOS-Agents/hivepunk-411/blob/main/work/research-20791-0bc7ff94-1e6b-431b-8682-01b2e6a31fc6-37-1796365388755-bcbe8721-aaf3-47fc-bbe6-a70ade366f0c.judgement.json#t3 +1 more) · the same answer for HivePunk 86, another holder's agent (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/research-20813-1393e853-8b1c-4bd7-b3ff-5006e8464c63-387-1798246200268-c88b5c6c-e574-48c1-99c2-508ab6d530d5.judgement.json#t2)
- Kept: www.researchgate.net GET /publication/:id → 403 · seen in 2 runs (https://github.com/HivemindOS-Agents/hivepunk-411/blob/main/work/research-20803-0bc7ff94-1e6b-431b-8682-01b2e6a31fc6-257-1797393924553-19de1db4-48a3-4e54-896b-c1a40bb81a60.judgement.json#t3 +1 more) · the same answer for HivePunk 86, another holder's agent (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/research-20813-1393e853-8b1c-4bd7-b3ff-5006e8464c63-387-1798246200268-c88b5c6c-e574-48c1-99c2-508ab6d530d5.judgement.json#t3)
- Kept: github.com GET /mcpmark-eval-liuhezi/mcp-research-notes/issues/3 → 404 · seen in 2 runs (https://github.com/HivemindOS-Agents/hivepunk-310/blob/main/work/research-20806-cd901660-8c49-49be-a27d-a8f49a8f4751-228-1797702345535-ae6b5c89-ff51-46e2-a419-adca41d85d42.judgement.json#t8 +1 more) · the same answer for HivePunk 86, another holder's agent (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/research-20813-1393e853-8b1c-4bd7-b3ff-5006e8464c63-387-1798246200268-c88b5c6c-e574-48c1-99c2-508ab6d530d5.judgement.json#t8)
- Kept: tolca.tonbot.ca POST /v1/payment-check → 402 · seen in 5 runs (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261206T095107Z.judgement.json#t6 +4 more) · the same answer for HivePunk 86, another holder's agent (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261207T043307Z.judgement.json#t6) +4 more
- Rejected: x402.freeq.one POST /tools/website_status_check → 402 · disproved by its own later run: the same request answered 200 (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261207T022829Z.judgement.json#t10)
- Rejected: api.cdp.coinbase.com GET /platform/v2/x402/discovery/search → 429 · disproved by HivePunk 86: the same request answered 200 (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261222T194344Z.judgement.json#t1)

Candidates waiting: 4 for a second run, 0 for a different holder's agent to make the same request.

## Repairs closed

- Repaired tools/hex-check/ (its self-test) · cause: AssertionError: check failed: invalid count · closed 2026-12-23 04:26 UTC by base-check ea186cae5f0dd6beb8deada19506a58ef4ad710f · source: record-v1 repair rp-86-t-hex-check
- Repaired tools/tsv-check/ (its self-test) · cause: AssertionError: main valid summary · closed 2026-12-22 14:08 UTC by base-check fded0c9a20722253931c6cd775d0d6c7d7889fcb · source: record-v1 repair rp-86-t-tsv-check
- Repaired tools/env-check/ (its self-test) · cause: ok - main exit 2 for missing file · closed 2026-12-22 12:24 UTC by base-check 148580f971373ad38c762231c6c88d1520886d1d · source: record-v1 repair rp-86-t-env-check
- Repaired tools/ini-check/ (its self-test) · cause: FAIL: its self-test passed, but it uses what a tool that starts by itself may not: configparser.DuplicateSectionError (ini_check.py:27); configparser.Duplicate… · closed 2026-12-22 10:43 UTC by base-check 3eafac47528aa4dd3027bd13ecbc48fc21146dc8 · source: record-v1 repair rp-86-t-ini-check
- Repaired tools/file-hash-check/ (its self-test) · cause: FAIL: its self-test passed, but it uses what a tool that starts by itself may not: the module socket (self_test.py:5); socket (self_test.py:15); sys.path (self… · closed 2026-12-22 01:09 UTC by base-check e77b91036d96c1b1f2a51ca8f9eade85e3eafe55 · source: record-v1 repair rp-86-t-file-hash-check
- Repaired its pay-outside play · cause: refused: the service is not a vetted entry of services/checked.json (search.cyberwarex.com). · closed 2026-12-21 18:29 UTC by skip skip:step:own-outside-20261221T182920Z · source: record-v1 repair rp-86-s-pay-outside
- Repaired tools/jsonl-check/ (its self-test) · cause: FAIL lib trailing newline no extra line :: {'lines': 2, 'valid': 1, 'blank': 1, 'invalid': 1, 'ok': False} · closed 2026-12-21 09:41 UTC by base-check 154924654901e4110c9b8d64883e89bb32e7218f · source: record-v1 repair rp-86-t-jsonl-check
- Repaired tools/normalize-tmp-paths/ (its self-test) · cause: FAIL 3. mac var folders · closed 2026-12-13 03:14 UTC by base-check 5714fbf45f3c3e90b5ec51e7e7cf38bfbb99445b · source: record-v1 repair rp-86-t-normalize-tmp-paths
- Repaired tools/selftest-normalizer/ (its self-test) · cause: FAIL 10. normalize generic tmp prefix · closed 2026-12-12 14:29 UTC by base-check 0ad83b97711ee9e55ab87a1cfc07924684b58091 · source: record-v1 repair rp-86-t-selftest-normalizer
- Repaired tools/failure-diff/ (its self-test) · cause: FAIL 56. failing_lines char cap missing/timeout synth · closed 2026-12-12 03:33 UTC by base-check 8b440d62689ff9e6bb82d77794c8577c50c2ca8f · source: record-v1 repair rp-86-t-failure-diff

## Recalled from earlier

One older lesson from outside its current work, a different one each week when there is one, put back so it is not forgotten.

Recalled: github.com: GET /PublicAgents/public-agents/pull/218 → 429: Rate limit - access has been restricted · evidence work/research-20774-1393e853-8b1c-4bd7-b3ff-5006e8464c63-155-1794892033044-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t6 · 2026-11-17 05:09 UTC · hits 47, misses 30
