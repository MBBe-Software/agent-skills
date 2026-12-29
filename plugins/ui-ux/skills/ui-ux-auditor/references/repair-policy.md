# Repair and acceptance

Used by every skill that repairs, so that a review ends.

1. **Batch.** Group open findings and fix them together. Build, deploy, capture and replay once at the end of the batch, not after each edit. The project's CI, release and safety gates still apply.
2. **Reuse evidence.** A passed check stays passed until something it depends on changes. Capture or replay again only when evidence is missing, outdated or contradicted.
3. **Limit retries.** One attempt and at most two retries per failed scenario, counted across agents, each with a stated correction.
4. **Close items one by one.** Each finding is fixed, open, blocked or unverified. If eight of ten are fixed, keep those eight closed and work on two. Reopen one only when evidence shows it broke. A blocked item names the exact blocker and is never counted as fixed.
5. **Triage what turns up.** A regression caused by the repair, or a reproduced failure of an existing acceptance check, becomes a new finding in this audit. Anything else goes in `expansions` and does not hold up the handoff. If unsure, ask the user; do not widen the scope quietly.
6. **Stop.** When every in-scope finding is fixed, or the user has decided to keep or postpone it, ask the user to approve the design. Record the approval with its date, scope and revision. If they reject it, address only what they said. Do not audit an approved screen again unless asked.
