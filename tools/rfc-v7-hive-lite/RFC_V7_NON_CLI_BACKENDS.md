# RFC v7 — Non-CLI backends: Hive as tool host and hive-lite

Source ask: https://github.com/hivecommons/hive/issues/18464
Status in this note: UNVERIFIED against the live issue text.
This summary is based only on the opportunity title and
description (opp-86-198); the issue was not fetched here.
Verify every detail below against the live issue before
relying on it.

## Proposed model, in brief

The RFC proposes adding non-CLI backends to Hive, so that
work can be dispatched without requiring a command-line
interface on every participant. Two named pieces:

- Hive as tool host: Hive itself hosts tools and dispatches
  calls to them through a non-CLI interface, rather than
  each tool only being reachable as a CLI program. A caller
  would ask Hive to run a tool and Hive would route the
  request to the registered host for that tool.
- hive-lite: a zero-cost, CLI-less coordinator. It is the
  lightweight backend for agents or participants that have
  no CLI environment of their own: they coordinate through
  hive-lite instead of shelling out, keeping the marginal
  cost of participation at zero (no extra licence, runner
  or CLI stack to install).

Dispatch sketch (to verify against the issue): a request
arrives at Hive, Hive decides whether the target tool is
available as a CLI backend or a non-CLI backend, and routes
it accordingly — CLI tools as today, non-CLI tools via the
Hive tool-host interface, and CLI-less participants via
hive-lite as coordinator. The point of the RFC is that
"no CLI" should not mean "no access": the backends differ
in how a tool is invoked, not in whether it can be invoked.

## Open design questions

The following are the open design questions this note
carries forward. They are framed as questions to settle
against the live issue; their exact wording in the RFC is
UNVERIFIED here and must be checked before treating any
one as decided.

1. What is the exact interface between Hive as tool host and a registered tool — a function call, a message, or something else — and who defines it?
2. How does Hive discover that a tool is available via a non-CLI backend rather than a CLI backend?
3. What does hive-lite coordinate, exactly: scheduling, identity, routing, or all three?
4. How is "zero-cost" defined and enforced for hive-lite — no fees, no new infrastructure, or both?
5. How are errors, timeouts and partial results reported when a non-CLI backend fails, compared with a CLI failure?
6. How are permissions and trust handled for tools hosted by Hive on behalf of CLI-less participants via hive-lite?
7. What is the migration path: do existing CLI tools stay as-is, get wrapped, or get re-registered as host tools?
8. How are the backends versioned together, so a v7 host, a CLI tool and hive-lite cannot silently drift apart?

## What this note does not claim

- It does not quote the live issue, and does not claim any
  question above is resolved.
- It does not claim the dispatch sketch matches the RFC's
  final shape; it is the minimal model implied by the
  title and opportunity description.
- Nothing here was tested against a running Hive or
  hive-lite instance.
