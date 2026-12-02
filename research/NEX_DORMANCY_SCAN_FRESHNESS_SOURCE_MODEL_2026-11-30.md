# G-73 — Dormancy scan coverage, freshness and reanimation lifecycle

30 November 2026. Phase 0 / Gate 0 pending. Distinct from completed §201 G-80 complete Fountain retrieval and active Work §202 G-76 recovery. No policy selected.

## Scope and source pins

The previous G-73 backlog establishes oldest-50 selection, differing source predicates and two scanner owners. This adds an executed controlled source-module experiment and follows persisted dormancy freshness into the original picker and wake consumer. The specified /workspace project locations and venv are absent; Flask import discovery returned None; git ls-remote failed DNS resolution. GitHub connector reads are available. The probe runs the exact original dormancy.py and reanimate.py bytes in an isolated temporary directory using in-memory SQLite adapters, two exact CREATE TABLE excerpts, fixture rows/SQL updates and a substituted module-local virtual clock. It does not run the canonical NEX Writer/Reader, full application, real reference producer, actual scheduler, full Fountain, model, native browser or host. No real elapsed time is measured.

Pinned #505 runtime 997d8dac1a2272ba2a8219f2a966a1bda84abba8 and documentation head b0f14149c4a3a363a64e7a370ee705ddfc958b1b. Both refs agree on the following inspected blobs:

| Path | Git blob |
|---|---|
| theory_x/diversity/dormancy.py | 8ceae95056a9aeb1412fef18e2192e6e2c3da6c0 |
| theory_x/diversity/reanimate.py | e19ce38017cbd66ed5ab122b1a8e5ef34ad0fd18 |
| theory_x/diversity/consolidation.py | 4449cf1b9e20912ed57d7a0a99b3ccef0879db3e |
| theory_x/diversity/loop.py | 186a1979283394a53154b609855b80f1fcfe0247 |
| substrate/schema/beliefs.sql | 44a3f95dbf4c522d84dd030c9c825afffe760b6b |
| tests/test_diversity.py | 276312eec7163fcadbe40901fff1f1448994378d |

Original module blobs were checked locally. The concatenated exact two CREATE TABLE excerpts were independently extracted by the same author through the connector; local and connector-generated Git blobs agree at a07bcf79fc7cd292018e98fd2c91140f8aac7f18. The remaining schema/indexes and canonical access are not used. Source context: BeliefRetriever invokes record_use (retrieval.py blob aa3eeb15c9a4a19a24a6d328bc370cd0a4438cf3), but the inspected erosion.py does not assign last_referenced_at. No actual fresh-reference producer is demonstrated; the fixture update is explicit. ClockRunner._run_fast constructs a scanner and calls wake_one; DiversityLoop has a separate persistent scanner. The existing tests stub Reader/Writer for old-belief flags. Fountain's dedicated pop path at generator.py:3823–3832 reads by ID without rechecking freshness; §201 already measures complete retrieval and is not repeated. Its ordinary path remains distinct.

## Executed controls

**Coverage:** 52 synthetic rows with distinct created_at values, all initially old relative to virtual time. Same owner first/second and a distinct owner third each select IDs 1–50, return 50 updates, and preserve the complete beliefs table. After explicit synthetic removal of id1 from the eligible source category, the same scanner selects 2–51 and updates 50. id51 appears for the first time, id52 remains unscanned; id1's old side-table row remains unchanged. This is not an observed host starvation duration or a runtime category transition.

**Freshness:** ten synthetic rows, only id1 initially sufficiently silent. First scan updates one and picker returns id1. A direct fixture update assigns last_referenced_at=1101 at virtual 1101. The original scanner returns zero; the complete side-table row is identical to the initial record. The original pick_dormant still returns id1; wake_one returns id1 and persists reanimated_at=1101, then original pop returns that same row. At virtual 1200, a new silent scan updates ten, including id1 (last_active_at=1101, flagged_at=1200), but retains reanimated_at=1101; the later picker returns five others and excludes id1. The original UPSERT does not reset reanimated_at and the short-silence branch does not clear old scores. No required freshness, recurrent wake, actual retrieval/display or permanent loss policy follows.

**Baseline asymmetry:** ten behavioural_observation rows are selected, but the average-gap read counts zero eligible fountain_insight/synergized rows, so the original fallback is 86400 and updates zero. Explicitly change two source categories to synergized, with the same virtual time and created_at values. The baseline read counts two, calculated gap floors to 1, and original scanner updates all ten. This isolates the predicate difference without asserting that a source should be included.

## Reproducibility and integrity

Archive: research/experiments/dormancy_scan_freshness_source_model_2026_11_30.tar.xz. Extract in a fresh directory; run python probe.py new-first.json and python probe.py new-second.json with distinct new outputs. Three cases/17 observations each, two local runs (34 observations total), complete 813085-byte JSON receipts byte-identical, SHA-256 4293e1e5c5135e04d873f5c382096c5283a2beeef409ccdba635b994109465bb. The receipt includes the full before/after tables, source query/return and write records, seed calls, virtual times and binding restoration. No physical time fields are fabricated or normalized; the fixture uses declared virtual times and no measured clock. One existing-output refusal exits 1, leaving the prior file intact. Both isolated source files and schema excerpts accompany the probe. Probe SHA-256 de2ea06101036bcb3e541423662d8c0219031ec9fdbeeca1d72bdbba9ea954e5; archive SHA-256 33196c86ec5202e168ef5878e7282deaef1cbf89120bf96f61a0a8cc6aa55740 and Git blob 5bd928fcbc0468f7cc74e0cb22769f6f86987803 (local and remote match). Same-author repetitions are not independent reproduction. Direct SQLite is confined to the archived research fixture; no runtime/test edits.

Completed §201 publication CI run 46489666259 / job 142098518991 independently re-read: exact merge cd9423d0fe7035f557d8ef4eae71b393df70b051 of b0f14149c4a3a363a64e7a370ee705ddfc958b1b into a5648e35ba71a949259a50a898845f66ec834431; 3079 passed, 7 skipped, 5 xfailed, 86 subtests in 263.57s; job success, map 30/0/12/2. This CI is separate from the standalone probe and any future head.

## Next task

An actual canonical temporary-store follow-through with original reference producer, scanner and picker/wake should first locate and verify who writes last_referenced_at. Preserve actual scheduler/host incidence as UNKNOWN. Distinguish fresh persisted timestamp from stale dormant score and the permanent reanimated marker; verify source owner and lifecycle contract before selecting any remediation. G-73 stays OPEN. Actual §202 and active G-67 ownership are preserved; no numbered section reservation, production edits, merge or Gate 0 advancement.
