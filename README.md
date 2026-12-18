# Dark Factory — Exposure (team alfitoms)

A five-seat autonomous coding-agent factory on BAND builds the Exposure
service from one human dispatch per stage, with no human steering after
dispatch. Only the Lead delegates, one seat at a time.

## Layout

- `FACTORY.md` — factory design: seats, models, protocol, costs
- `mandates/` — one mandate per seat (Lead, Builder Core, Builder Surface,
  Tester, Verifier)
- `stage-1/` — the stage-1 service as written by the factory seats
- `usage.json` — measured model usage from the seat runner's own log
- `room.json` — BAND room log export

## Status, stated plainly

Stage 1 is partially built. The factory's binding constraint was the Groq
free tier: a measured 100 requests/day per model pool (not the 1,000/day
originally assumed), so Builder Core repeatedly hit daily backoff and the
chain restarted across several rooms. No Verifier PASS verdict was reached
for stage 1; stages 2–4 were not started and are not claimed.
