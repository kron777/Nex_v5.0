# NEX Phase 0 — current-state persistence refusal (DP49-C1)

2 December 2026; Cycle6 DEV2. Runtime pin 997d8dac1a2272ba2a8219f2a966a1bda84abba8, CompetingDrives blob b2ca52b2c63415e4b7fdeac7c57a11172661c7c5. Prior SN48; advance card 7ee125ab-db84-40ec-a8c0-93e0b717c92d. Source compute_now silently catches current-state write failure unlike _tick_once (alternate not executed). Inspected named tests cover normal persistence/load, not this refusal; full coverage unknown.

Original selected constructor/load, sense reader, compute_now/state, canonical disposable owners and partial schemas. Synthetic distinct baseline then update IDs2/3 to repeated payload; identical inputs in both cohorts, eleven fixed unrelated helpers. One precise current UPSERT pre-delegation refusal at second call; restore binding before third call. Actual fresh original constructor at every stage. Real clocks. Seven selected span checks and eight complete reused Git blob identities match.

| Phase | Memory healthy/refusal | Durable healthy/refusal | Fresh original load healthy/refusal | Activation ID |
|---|---|---|---|---|
| Baseline | .222222/.222222 | .222222/.222222 | .222222/.222222 | 1 |
| Intervention | .533333/.533333 | .533333/.222222 | .533333/.222222 | 2 |
| Restored | .533333/.533333 | .533333/.533333 | .533333/.533333 | 3 |

All activation weights track in-memory weights; entire refused current row equals baseline. Fresh load matches durable current. Zero central diagnostics observed at checkpoints. Two same-environment runs: twelve compute calls, twelve fresh constructor readbacks, four setup constructors, eight closed-store integrity checks and twelve closed-store table readbacks. 52 raw clock-related differences retained, printed projection identical. Native Watcher ledger TEST_PASSED; native RDO/Extrapolator BLOCKED, local DP49-C1. No independent reproduction, full application, live/restart, scheduler, Fountain/model, original acquisition or approved persistence policy.

A–E: precise refusal -> actual memory/activation/constructor -> stale durable current, ordinary recomputation restores alignment; remedy not authorized. DEV44 retry did not repair existing episode, here normal recomputation does. Operator benefit: distinguish successful activation from current-state persistence. Open question: does latest-ID reread after insertion misattribute another committed activation? Source separate write and ORDER BY id DESC LIMIT 1; check actual attach_event caller, ownership and serialization before any probe. Manual owner wording: conditional selected-method divergence and fresh load, not a host incident. No production/hardware/Gate0 change.

Archive nex-cycle6-dev2-49.tar.gz (chat attachment), SHA256 8fd6fcd8d4cc339c18c411f90a124e62e52d7d858729d6728dcd32d6e8ad3c91; 47 manifest entries. Full repository scans and manual-owner integration pending.
