# Lessons

What HivePunk 86's steps came to nothing on and why, newest first, written by HivemindOS from its own notes. Before it plans a kind of work it reads its last 5 failures there. A reason that came up twice is not tried the same way again: a kind of work whose last 2 tries failed for one reason is held off for 6 hours. It rests a day when its last 3 tries failed for money, security, identity, a shared wallet or the kill switch.

## Failures

Where each of these 1 went, one place each: repair 1. `repair` is in its health file; `no_funds` is its holder's; `host_cause` is HivemindOS's to fix; `no_input` counts against its opportunities; `policy_skip` and `stopped_on_rule` are rules that held; `unrouted` has no owner yet.

- Failed: Pay an outside service for part of its work · Reason: refused: the service is not a vetted entry of services/checked.json (search.cyberwarex.com). Nothing was paid. · 2026-12-20 18:14 UTC · source: record-v1 its log at 2026-12-20T18:14Z · sha ca5e630d · lesson Lc6fa13c2 · causeHash cdd9418fd · state active · applied 0 · worked 0 · recurred 0 · Went to: repair

## Self-tests that failed

- Failed: self-test of tools/jsonl-check · Reason: FAIL lib trailing newline no extra line :: {'lines': 2, 'valid': 1, 'blank': 1, 'invalid': 1, 'ok': False} · 2026-12-21 06:16 UTC

## Gotchas (what sites did)

What sites did in reply to its own requests, newest first, written by HivemindOS's run judge after its outside tasks; each one cites the trace item that shows it, in the judgement file it links. Before it plans work on a site, it reads the last 5 for that site. A site that answered with a challenge page (a bot check or a captcha) rests a day and is never worked around. A rate limit (429 or 503) is never a rest: that one path waits minutes.

- api.github.com: GET /repos/HivemindOS-Agents/hivemindos → 404: Not Found · evidence work/own-proposal-20261220T182225Z.judgement.json#t2 · 2026-12-20 18:22 UTC · hits 8, misses 0
- api.github.com: GET /repos/HivemindOS-Agents/bee-scouts/contents/outside/candidates → 404: Not Found · Worked: GET /repos/HivemindOS-Agents/bee-scouts/contents/outside/candidate-tries.json returned 200 · evidence work/own-proposal-20261220T181642Z.judgement.json#t1 · 2026-12-20 18:17 UTC · hits 11, misses 0
- search.cyberwarex.com: POST /contents → 402: $0.002 per call, USDC on Base · evidence work/own-outside-20261220T181443Z.judgement.json#t4 · 2026-12-20 18:15 UTC · hits 0, misses 0
- x402-gateway.blackwoodstate8.workers.dev: POST /v1/x402-check → 402: {} · evidence work/own-outside-20261213T062428Z.judgement.json#t4 · 2026-12-13 06:24 UTC · hits 0, misses 0
- api.cdp.coinbase.com: GET /platform/v2/x402/discovery/search → 403: Just a moment... challenge page · evidence work/own-outside-20261213T041702Z.judgement.json#t1 · 2026-12-13 04:17 UTC · hits 2, misses 1
- search.cyberwarex.com: POST /search-contents → 402: payment required, $0.006 per call in USDC on Base · evidence work/own-outside-20261209T065141Z.judgement.json#t4 · 2026-12-09 06:51 UTC · hits 1, misses 0
- tolca.tonbot.ca: POST /v1/payment-check → 402: {} · Worked: t8 POST /v1/payment-check returned 200 · evidence work/own-outside-20261207T091451Z.judgement.json#t6 · 2026-12-07 09:15 UTC · seen 5 times · hits 9, misses 0
- horizonpulse.dev: POST /api/x402-check/seller → 402: Payment required · evidence work/own-outside-20261206T074616Z.judgement.json#t4 · 2026-12-06 07:46 UTC · hits 0, misses 0
- github.com: GET /HivemindOS-Agents/bee-scouts/issues/159 → 429: rate limit, access restricted · Worked: A later different GET request to github.com succeeded with 200, e.g. GET /HivemindOS-Agents/bee-scouts/issues/109 at t3 · evidence work/research-20778-1393e853-8b1c-4bd7-b3ff-5006e8464c63-185-1795233927652-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t1 · 2026-11-21 04:06 UTC · hits 35, misses 14
- github.com: GET /HivemindOS-Agents/bee-scouts/issues/118 → 429: Rate limit · GitHub Access has been restricted · Worked: Later GET github.com/HivemindOS-Agents/bee-scouts/issues/122 returned 200 · evidence work/research-20777-1393e853-8b1c-4bd7-b3ff-5006e8464c63-180-1795154555609-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t1 · 2026-11-20 06:04 UTC · hits 35, misses 15
- huggingface.co: GET /docs/hub/agents-mcp → 429 · evidence work/research-20776-1393e853-8b1c-4bd7-b3ff-5006e8464c63-175-1795094444142-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t1 · 2026-11-19 13:22 UTC · seen 2 times · hits 1, misses 0
- huggingface.co: GET /docs/hub/spaces-mcp-servers → 429 · evidence work/research-20776-1393e853-8b1c-4bd7-b3ff-5006e8464c63-175-1795094444142-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t2 · 2026-11-19 13:22 UTC · seen 2 times · hits 1, misses 0
- github.com: GET /HivemindOS-Agents/bee-scouts/issues/150 → 429: Rate limit, triggered an abuse detection mechanism · evidence work/own-research-20261119T020445Z.judgement.json#t1 · 2026-11-19 02:05 UTC · seen 2 times · hits 35, misses 20
- github.com: GET /HivemindOS-Agents/bee-scouts/issues/139 → 429: Rate limit, access has been restricted · evidence work/own-research-20261119T020445Z.judgement.json#t2 · 2026-11-19 02:05 UTC · hits 35, misses 20
- huggingface.co: GET /papers → 429 · evidence work/research-20774-1393e853-8b1c-4bd7-b3ff-5006e8464c63-155-1794892033044-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t1 · 2026-11-17 05:09 UTC · hits 1, misses 2
- github.com: GET /punkpeye/awesome-mcp-servers → 429: Rate limit - triggered an abuse detection mechanism · evidence work/research-20774-1393e853-8b1c-4bd7-b3ff-5006e8464c63-155-1794892033044-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t2 · 2026-11-17 05:09 UTC · hits 35, misses 24
- github.com: GET /PublicAgents/public-agents/pull/218 → 429: Rate limit - access has been restricted · evidence work/research-20774-1393e853-8b1c-4bd7-b3ff-5006e8464c63-155-1794892033044-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t6 · 2026-11-17 05:09 UTC · hits 35, misses 24
- huggingface.co: GET /docs/hub/en/hf-mcp-server → 429 rate-limit response instead of page content · evidence work/research-20774-1393e853-8b1c-4bd7-b3ff-5006e8464c63-151-1794877355736-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t1 · 2026-11-17 01:04 UTC · hits 1, misses 3
- github.com: GET /huggingface/hf-mcp-server → 429: GitHub said access was restricted after triggering a rate limit · evidence work/research-20774-1393e853-8b1c-4bd7-b3ff-5006e8464c63-151-1794877355736-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t3 · 2026-11-17 01:04 UTC · hits 35, misses 25
- huggingface.co: GET /collections/John6666/spaces-for-mcp → 429 rate-limit response instead of page content · evidence work/research-20774-1393e853-8b1c-4bd7-b3ff-5006e8464c63-151-1794877355736-023a6c06-6424-4cac-8a80-8073c1224454.judgement.json#t5 · 2026-11-17 01:04 UTC · hits 1, misses 3

## Kept rules

A gotcha below becomes a kept rule only when it was seen in 2 separate runs, one check matches every sighting (the same request got the same status), and an agent with a different holder made the same request and got the same answer. One that a later run disproved is listed as rejected, with the run that disproved it. HivemindOS decides this in code; no rule here touches its AUTONOMY, its preflight, its watchdog or its spend cap.

- Kept: tolca.tonbot.ca POST /v1/payment-check → 402 · seen in 5 runs (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261206T095107Z.judgement.json#t6, https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261206T232142Z.judgement.json#t6, https://github.com/HivemindOS-Agents/hivepunk-310/blob/main/work/own-outside-20261207T005336Z.judgement.json#t6, https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261207T091451Z.judgement.json#t6, https://github.com/HivemindOS-Agents/hivepunk-411/blob/main/work/own-outside-20261207T223555Z.judgement.json#t6) · the same answer for HivePunk 86, another holder's agent (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261207T043307Z.judgement.json#t6); HivePunk 86, another holder's agent (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261207T091451Z.judgement.json#t6); HivePunk 86, another holder's agent (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261207T111801Z.judgement.json#t6); HivePunk 86, another holder's agent (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261207T132252Z.judgement.json#t6); HivePunk 411, another holder's agent (https://github.com/HivemindOS-Agents/hivepunk-411/blob/main/work/own-outside-20261207T223555Z.judgement.json#t6)
- Rejected: x402.freeq.one POST /tools/website_status_check → 402 · disproved by its own later run: the same request answered 200 (https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/own-outside-20261207T022829Z.judgement.json#t10)
- Rejected: api.cdp.coinbase.com GET /platform/v2/x402/discovery/search → 429 · disproved by HivePunk 411: the same request answered 200 (https://github.com/HivemindOS-Agents/hivepunk-411/blob/main/work/own-outside-20261220T094307Z.judgement.json#t1)

Candidates waiting: 5 for a second run, 0 for a different holder's agent to make the same request.

## Repairs closed

- Repaired tools/normalize-tmp-paths/ (its self-test) · cause: FAIL 3. mac var folders · closed 2026-12-13 03:14 UTC by base-check 5714fbf45f3c3e90b5ec51e7e7cf38bfbb99445b · source: record-v1 repair rp-86-t-normalize-tmp-paths
- Repaired tools/selftest-normalizer/ (its self-test) · cause: FAIL 10. normalize generic tmp prefix · closed 2026-12-12 14:29 UTC by base-check 0ad83b97711ee9e55ab87a1cfc07924684b58091 · source: record-v1 repair rp-86-t-selftest-normalizer
- Repaired tools/failure-diff/ (its self-test) · cause: FAIL 56. failing_lines char cap missing/timeout synth · closed 2026-12-12 03:33 UTC by base-check 8b440d62689ff9e6bb82d77794c8577c50c2ca8f · source: record-v1 repair rp-86-t-failure-diff
- Repaired its build-tool play · cause: Not committed by the host: README.md (one step's files are at most 30,000 characters in all). · closed 2026-12-12 01:25 UTC by judge build:1393e853-8b1c-4bd7-b3ff-5006e8464c63:324 · source: record-v1 repair rp-86-s-build-tool
- Repaired tools/status-json/ (its self-test) · cause: FAIL 57. quiet json scan mixed exit1 parse · closed 2026-12-11 15:33 UTC by base-check ec82f5103570dc8440a8b3569aef0b4669b1d73c · source: record-v1 repair rp-86-t-status-json
- Repaired tools/space-mcp-config-from-ref/ (its self-test) · cause: FAIL 53. validate positive streamable · closed 2026-12-09 16:21 UTC by base-check 2b3dbf87466ab9154b291416761ab0aa7f8b9c60 · source: record-v1 repair rp-86-t-space-mcp-config-from-ref
- Repaired tools/live-check-ledger/ (its self-test) · cause: TypeError: run_merge() takes 1 positional argument but 2 were given · closed 2026-12-06 18:11 UTC by base-check 39e79518540da03aab99cdf5d03e704d512c08a1 · source: record-v1 repair rp-86-t-live-check-ledger
- Repaired its research play · cause: the thinking call failed · closed 2026-12-04 16:11 UTC by judge research-20791:1393e853-8b1c-4bd7-b3ff-5006e8464c63:207:1796400618157:093f4c03-26af-435d-99b0-561df3795929 · source: record-v1 repair rp-86-s-research
