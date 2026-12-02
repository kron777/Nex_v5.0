# G-54/G-75 — Warrant recorder outputs versus actual scorer inputs (extracted source)

30 November 2026. Phase 0 / Gate 0 pending. Separate unnumbered addendum; Work §200 remains reserved. This extends, rather than repeats, the G-74 persisted-membership SQL fixture. No production, policy, activation, or frozen-authority change.

## Source and scope

The exact runtime locator is 997d8dac1a2272ba2a8219f2a966a1bda84abba8. The following source blobs were read at that locator and the starting draft head 5dc3c0915e5193b299bf75360ea7dff59fff2a57; they match:
- theory_x/stage_warrant/warrant.py: 1c7dba3f745b84e55a8598e265d3f08b27249521
- theory_x/stage_warrant/recorder.py: 540e41b5b12fc142dcfebb6c265194fc11e19c60
- tools/warrant_validate.py: 19f0873c65fa97c192ed4cdba421a6d7dc6df8c5 (read at both refs)
- tests/test_warrant.py: 99e639bcf3bd8c1f6e5ab1acbf5b61f20e438b51
- tests/test_warrant_recorder.py: 344c6327605365f57cf50324abfb33ec73b90df8 (read at starting head; existing source map identifies this blob at runtime ref, not separately fetched at runtime ref in this execution)

WarrantRecorder.survival_cycle writes belief_survival at lines 230–237. use_cycle selects raw retrieval, Fountain anchor, synergizer, lineage and arc records and writes belief_use_day and recomputed belief_use_days at 348–383. compute_all reads beliefs and promotion history, edges, lineage, synergizer and arc rows, then raw Fountain anchor, walk-anchor snapshot, non-identity retrieval and harmonizer events at 135–210. None of these ten original statements reads the recorder's three output tables or belief_warrant. persist (219–237) writes belief_warrant; WarrantPass.run_once (257–262) calls compute_all then persist. The validator (57–69) recomputes W and reads current metadata; its group and retrieved-set analysis (91–180) uses this in-memory W, not the persisted score. The validator itself was not executed. The G-54 source asymmetry concerning walk anchors remains distinct: its previously documented normal launch restriction is not tested here. G-75 normal boot remains record-only in the inspected sources; no live activation claim. Existing tests cover survival, identity-block exclusion and recorder outputs separately. A repository-wide persisted-score consumer is still NOT LOCATED, not proven absent.

The known /workspace checkouts and venv were absent, Flask unavailable, direct git ls-remote failed DNS. The experiment therefore executes only exact extracted original scorer constants and functions, warrant.py lines 60–210, using injected Reader/db_paths, synthetic SQLite in-memory schemas, direct fixture changes, and explicit fixed now. The copied excerpt Git blob a84809d6dd7954248efd0c870a3c1e483860a63e matches the connector-generated source slice; SHA-256 92074d0fdc64dc1fc9e50eb98f65585043aebebc6b481e3e4ca8a381e52c679f. No original runtime module import, actual canonical owners, Recorder, persist, WarrantPass, validator, background loop, model or host execution. No clock patch or live retention policy tested.

## Results

Two fixture beliefs: unlocked T6 held for seven fixture days, and locked T1 positive control. In the same databases within each run, six sequential observations:
1. Baseline: T6 survival 0.6321205588285577, sustain_days 0, warrant 0.22124219558999517.
2. Synthetic recorder day rows and summary for two distinct days, one failed survival record and synthetic persisted warrant 0.99: complete computed score dictionaries unchanged.
3. Add two raw non-identity retrievals on distinct days: T6 sustain_days 2, sustain 0.3562071871080222, warrant 0.3459147110778029; survival unchanged.
4. Explicit fixture deletion of the raw retrieval rows with recorder rows retained: full score returns to baseline.
5. Add one raw harmonizer paradox event covering both rows: T6 survival and warrant zero; locked T1 remains unchanged because the locked-keystone branch precedes marked handling.
6. Delete that fixture mark: full score returns to baseline.

The locked T1 control is unchanged in all six cases. All ten actual excerpt-generated SQL statements execute per case, all before/after store snapshots match around compute_all, and no scorer query touches the recorder output or persisted score tables. This isolates scorer input dependence, not recorder correctness, actual event deletion, stale-score effect on chat, a requirement that the scorer consume summaries, or a selected fix.

## Reproduction and validation

Archive: research/experiments/warrant_recorder_scorer_input_boundary_2026_11_30.tar.xz. Extract into a new directory; run python probe.py /tmp/new-unique-output.json, choosing a nonexistent path outside the instrument directory. The same-author two full runs exit zero and produce byte-identical complete raw receipts SHA-256 35b7f02fb4778b8755e5058b0e22d32192f7c9d3c46d692d5c74c7d3edb1274a. Each contains six observations, complete synthetic stores, actual SQL calls and both complete score dictionaries. One existing-output refusal exits 2 and leaves original hash unchanged. No normalization, no physical clock fields suppressed (explicit fixture now). Both temporary databases close and synthetic substrate binding is removed. Archive SHA-256 f437639d40e877b1a5453bdcf2b040a3e68bcf26445d5e42edca6ef74d37ce63, Git blob d2d79ad05825b4e40d7bda656235d4d29ddc1af5, local and connector hashes match. Independent execution remains open.

Publication-parent G-81 head 5dc3c0915e5193b299bf75360ea7dff59fff2a57 completed CI run 46473130258/job 142040223824; actual checked-out merge 21e880db0620855b193d6847d81409964c694b5e into a5648e35ba71a949259a50a898845f66ec834431, 3079 passed / 7 skipped / 5 xfailed / 86 subtests in 253.59s. All job steps success, mind-map 30/0/12/2. This is parent CI, not standalone research or this publication's CI.

## Next boundary

Use original WarrantRecorder.use_cycle and survival_cycle with canonical temporary owners, followed by original compute_all and persistence under controlled raw-event versus recorded-summary variations. Confirm original reader and writer results, no unmeasured deletion policy, and retain raw diagnostics. Independently replay this source-only archive first where useful. G-54/G-74/G-75 remain open; no scoring/recording lifecycle, retention or consumer policy inferred. Work §200 and other active ownership preserved.
