# Surprise eligibility across three original consumers — Phase 0

Runtime pin #505: 997d8dac1a2272ba2a8219f2a966a1bda84abba8. The Work-owned prediction retry study's raw receipt remains unavailable; this distinct receiver experiment reuses the labelled synthetic source event in G69 run1, not actual Work producer rows. No producer rerun, live service, production change, full boot, inference, or governing policy change.

## Prediction and controlled test

The preceding G69 and episodic studies establish different identity units. The same persisted event should also encounter distinct admission rules: M1 uses triggered_at > start AND triggered_at <= end AND score > .8; episodic uses triggered_at > start AND score > .8 without an upper endpoint; SurpriseLoop uses triggered_at > cursor AND surprise_flag=1 with nonempty predicted and actual content, no numerical score or upper endpoint. Predictor source blob 86ead5defc516f758893c3dfc9e5f8f10c198ef5 (theory_x/stage_prediction/predictive_substrate.py lines 53–54,518–519) sets surprise and big-surprise flags at strict >.5 and >.8. High score with flag zero below is intentionally inconsistent synthetic evidence, not a natural producer outcome.

Two runs of eight isolated cohorts used original complete M1, episodic and SurpriseLoop modules and original Reader/Writer with partial schema, a single shared source event per cohort, explicit T=2000000000 and lower endpoint/cursor=T-600, capture-only VoiceClient with fixed response, original physical clocks. Fixture flags and diagnostics paths restored. Source Git blobs checked before and after. Three calls in fixed order: M1, episodic, SurpriseLoop. Event source rows unchanged; no errors recorded. The M1 number is peak_count (zero when no result); the others are successful inserts.

| Variation | M1 | Episode | Belief |
|---|---:|---:|---:|
| Baseline | 1 | 1 | 1 |
| Upper endpoint exactly T | 1 | 1 | 1 |
| One second after T | 0 | 1 | 1 |
| Lower endpoint exactly T-600 | 0 | 0 | 0 |
| Score exactly .8, flag 1 | 0 | 0 | 1 |
| Score .6, flag 1 | 0 | 0 | 1 |
| High score, flag 0 (synthetic inconsistency) | 1 | 1 | 0 |
| Actual content NULL | 1 | 1 | 0 |

Per run 24 consumer calls, four M1 requests and summaries, five episodes, five beliefs, 24 Writer lifecycles. The endpoint is historical fixture input, not a claim of future-dated live events. Counts cannot be treated as interchangeable observations. Differences in receiver admission rules are not automatically defects; the governing intent is unresolved.

## Evidence and audit

Full raw receipts retain actual clocks. First audit failed because a summary timestamp occurs twice (table and index), not once. First script and failure retained. Corrected audit requires exactly two positions for summary timestamps and exactly one for the other changed timestamps, and full byte agreement after replacing only those clock fields in memory. 41 raw differences, 18 exact DB clock positions, 48 copied canonical DB readbacks, zero unexplained. Original files unchanged; not raw-receipt identity or independent reproduction. Existing destination refusal retained.

Full archive supplied separately in scheduled turn, not in repository: nex-surprise-three-reader-eligibility-evidence-20261201.tar.xz (45632 bytes, SHA256 915cfc52edd27a875f01337632b99989a7dd0cc6cf45ffdc6f242d820a8daf81; 184 manifest entries). Driver SHA256 d8f0a57b95ebea13fbaa34500a53fda907012a0d44e2a507088d7125c3365f2d; raw receipts 7daca7e6ae308e9e8a3aa406221ab6ab83d9f4f75d06a33baad9522bc07223c3 and 7ee85cc9b56d5a73bd4ea929e65bb55df0e716874302b299ad99f40129d71e47; corrected audit 090609d57d4afb650d68ec475d197713f17cb4dc5f2cad05cf9488314476eadc; audit JSON a5323880577b6bbecb7e42700ef3566f5e1861c722b9cf7f57f1a51d777f07ef. Prior source row receipt g69run1/receipt.json and original module pins response1/receipt.json are included. Reproduce only in a disposable directory; commands and overwrite refusal documented in archive.

## Manual owner wording and next dependency

Append an unnumbered Phase 0 evidence note to owner-managed INDEX/mirror, manual, backlog and handoff: original isolated M1, episodic and SurpriseLoop agree on one baseline event but diverge on endpoint, score threshold, synthetic score/flag disagreement and absent actual content as shown above. This compares admission, not independent observations or correctness of policy. Held G69 #259 unchanged. Gate0 pending. No numbered section or authority change. Next distinguish prediction-row surprise-rate denominator from event-row counts using actual producer receipt or a labelled read-only source projection. Do not repeat the producer or claim actual Work counts without its raw evidence. Integration into five shared documents pending owner reconciliation.
