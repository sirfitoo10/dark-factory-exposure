# FACTORY.md — The Factory

Five coding-agent seats coordinate in one BAND room. A human sends one
dispatch per stage; after that the band plans, builds, tests and verifies
with no human steering. Only the Lead delegates, one seat at a time
(serialized), so quota and context stay bounded.

## Seats (actual harness and models)

All seats run a custom Groq seat runner (`groq_seat.py`, operator infra
outside this repo): BAND Agent API for room messages, Groq hosted
open-weight models for inference, a local bash tool in this repository,
per-seat git author identity, a cross-seat inference lock, rolling TPM
budgeting, small-chunk file writes, and error reports that @mention the
Lead for repair re-delegation.

| Seat | Role | Model | Provider |
|---|---|---|---|
| lead | Planner/integrator; never writes product code | openai/gpt-oss-120b | Groq (hosted) |
| builder-core | Internals: core logic and data handling | qwen/qwen3.8-27b | Groq (hosted) |
| builder-surface | Entry points, run docs, packaging | openai/gpt-oss-20b | Groq (hosted) |
| tester | Independent checks from acceptance criteria | openai/gpt-oss-20b | Groq (hosted) |
| verifier | Independent re-run and PASS/BLOCK gate | openai/gpt-oss-120b | Groq (hosted) |

Model pools are segmented so one seat cannot starve the others on the
free tier: Lead+Verifier share the 120b pool, Builder Core alone uses
qwen, Surface+Tester share the 20b pool. `harness usage` reads only
Claude Code/Codex logs, so this factory reports model/token usage here
and in `usage.json` from the runner's own usage log.

## Protocol

1. Lead breaks the stage spec into tasks, one owner each, numbered
   acceptance criteria, and delegates to exactly one seat at a time.
2. Builders write files in small chunks, run their own checks, commit
   under their own identity, and hand over to the Lead with evidence
   (exact command + result, commit hash).
3. Tester writes checks from the criteria, runs them on the exact
   commit, reports per-criterion results. Tester never edits product code.
4. Verifier independently re-runs checks and issues
   `VERDICT | stage: <n> | commit: <hash> | PASS` or `BLOCK`.
   Only a PASS closes a stage; nobody self-certifies.
5. Seat errors/step caps @mention the Lead, which re-delegates a repair
   (fix in place, small chunks) instead of the chain dying silently.

## Rehearsal evidence (what failed, what changed)

Four rehearsals before kick-off. Rehearsal #4: Builder Core corrupted a
chunk, looped rewrites, hit the 30-tool-step cap and errored without
mentioning anyone, so Tester/Verifier never ran. Fixes landed from that:
error @mentions Lead, delete-and-rewrite of a written file is blocked,
appending past a `__main__` guard is blocked, window trimming keeps the
assignment in context, and a salvage parser recovers oversized tool calls.

## Costs

Free tier only. Groq daily token pools are the binding constraint
(200k tokens/day per model pool at rehearsal time); the run is paced
across the event window rather than burning a day's quota in one sitting.
Measured per-seat usage is appended after the run.
