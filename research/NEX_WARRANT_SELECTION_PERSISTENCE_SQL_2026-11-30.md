# G-74: Warrant selection versus persisted result membership — SQL-only characterization

30 November 2026. Phase 0 / Gate 0 pending. No governing contract or remediation selected.

## Scope and prior coverage

The existing G-74 finding records that compute_all and survival_cycle do not exclude erosion_stage='retired' independently of tier. This study does not rediscover that source finding as a defect. It adds a bounded executed SQL contrast and follows the selected membership into the actual Warrant UPSERT statement. In particular, removal from the selected pool does not itself delete a previously persisted score. Prior G-74/G-75 distinctions and existing tests remain authoritative for their stated scope.

The runtime checkout and virtual environment locators /workspace/scratch/1b942bb52323/nex, /workspace/scratch/1b942bb52323/nex-test-venv/bin/python and /workspace/scratch/2c1bbb32384d/nex-limit50-docs were absent; /workspace itself was absent. Flask import discovery returned None and git ls-remote failed DNS resolution. GitHub connector access worked. Therefore this is an SQL-only exercise: no actual NEX Python function invocation, canonical Reader/Writer, full scoring, conflict checker, native browser, model, host or independent execution. The script creates its own in-memory database, executes the exact pinned beliefs table CREATE statement (not all schema objects), and uses synthetic rows, synthetic component scores, direct SQLite and explicit fixture times. No clock was patched; no physical timing was measured.

## Source identities and next consumers

Exact runtime locator 997d8dac1a2272ba2a8219f2a966a1bda84abba8, also compared against the actual starting documentation head ae34b1c6508dde5a738240d540c39c9ff6ed6292. All eleven named file blobs matched across both refs:

| Path | Git blob |
|---|---|
| theory_x/stage_warrant/warrant.py | 1c7dba3f745b84e55a8598e265d3f08b27249521 |
| theory_x/stage_warrant/recorder.py | 540e41b5b12fc142dcfebb6c265194fc11e19c60 |
| theory_x/stage3_world_model/retrieval.py | aa3eeb15c9a4a19a24a6d328bc370cd0a4438cf3 |
| theory_x/stage3_world_model/harmonizer.py | e72008ec21ad91e20cbdcfc73bacf14263e34382 |
| substrate/schema/beliefs.sql | 44a3f95dbf4c522d84dd030c9c825afffe760b6b |
| tools/warrant_validate.py | 19f0873c65fa97c192ed4cdba421a6d7dc6df8c5 |
| theory_x/stage6_fountain/generator.py | 26061914b1dd80858c3568217cd1ef0c49ce2c51 |
| tests/test_warrant_recorder.py | 344c6327605365f57cf50324abfb33ec73b90df8 |
| tests/test_warrant.py | 99e639bcf3bd8c1f6e5ab1acbf5b61f20e438b51 |
| theory_x/stage3_world_model/erosion.py | 93a80b9105d7510c58f793e40cecbb1364832d5b |
| theory_x/stage3_world_model/promotion.py | 035f89c34d0bd9391bc531107f7689f14a529042 |

Concatenated SQL literals independently extracted by a connector-side text operation from warrant.py:148–149,213–216,223–228; recorder.py:209–210; retrieval.py:162–166; warrant_validate.py:64; and exact beliefs.sql:5–23 were checked against the instrument text. This is a same-author source recheck, not an independent review.

compute_all builds the score dictionary over its unpaused tier<=7 rows. It separately reads branches from all beliefs and graph/use signals; this fixture does not compute those components. WarrantPass.run_once calls compute_all and persist; persist creates its table then batches UPSERTs for current result items, with no deletion in that function. The normal boot distinction (G-75) remains: WarrantPass's source docstring states that run.py constructs WarrantRecorder, not WarrantPass. The validator recomputes the scores and joins currently selected metadata; it does not read the previously persisted score table for that report.

Survival selection uses bands T3, T5–6 and T7 with unlocked/unpaused conditions, cursor and limit, then shadow_conflict_check, an append of verdicts and a cursor update. Only its initial band SQL is executed here; wrap, verdicts and append are not executed. Retrieval's ordinary SQL has a different tier/confidence predicate and also omits the marker; it is only a prefilter, not the complete ranked retrieval. The distinct Fountain identity-selection SQL at generator.py:1461–1465 expressly filters the marker; no claim that all retrieval paths treat it alike. Harmonizer source writes tier 8 (and unpauses/unlocks) during normal retirement; the synthetic lower-tier marker is not evidence of a normal producer or live row. The table permits that synthetic marker. Existing survival tests cover normal bands, locked/paused exclusion and rotation, not the lower-tier marker combination in the inspected fixture. GitHub code search returned no results for belief_warrant/erosion_stage/WarrantPass; additional persisted-table readers and lower-tier marker producers remain NOT LOCATED by that search, not proven absent.

## Executed controls

Nine explicit source rows include T3 external id1 and T3 retired id2, paused retired id3, locked retired id4, T8 external id5, T4 retired id6, low-confidence T6 retired id7, T7 retired id8 and locked T1 external id9. All synthetic contents match. Ties are not a ranking test. Initial source SQL selects score IDs [1,2,4,6,7,8,9]; initial survival windows [1,2]/[7]/[8]; ordinary retrieval candidate IDs sorted for comparison [1,2,4,6,9]. The separate validator membership matches score membership. Thus the lower-tier marker alone does not exclude a row; the distinct predicates and tier bands do.

The fixture applies only two explicit test SQL updates: pause id1 and set id2 tier 8, without invoking the real writers. The next score membership is [4,6,7,8,9], survival windows []/[7]/[8], retrieval candidates [4,6,9]. Fixed synthetic score components are passed only for selected IDs to the exact persistence UPSERT. Both excluded IDs still have their complete prior score rows, computed_at=1000, while id4 refreshes to 2000. Restoring the two fixture fields gives original source rows and initial membership; both scores refresh to 3000. All nine source rows survive each selection/UPSERT step unchanged. This demonstrates the statement-level persistence property; it does not establish stale-score consumption, actual score values, required cleanup, a lower-tier retired host population, or policy.

## Reproduction and integrity

Archive: research/experiments/warrant_selection_persistence_sql_2026_11_30.tar.xz. In a fresh directory, extract and run `python probe.py new-output.json` twice with different new destinations. Two local executions each passed three sequential observations and all assertions. Both full 37,619-byte JSON receipts match byte-for-byte, SHA-256 586252f0e58ec4c8d6980be590f8585bb97e0531d16a682e1dceae5653703b93. No raw differences, because all data and timestamps are declared synthetic constants and no wall-clock fields are used. The existing-output refusal exited 2; its stdout/stderr are retained, and the original receipt hash remained unchanged. Probe SHA-256 c1401676cabf7fb95f80ba502af60df2a0d31dabd60d12eea167ec0b9f79ee9e. Archive SHA-256 5d8d53599c2a135096ab129ea8da618d7a2a067f997ad8c84916f789be9374d4; local and remote Git blob 1af003ad102514c6cd5fbe660001fe19589ff05e. Direct SQLite is confined to the archived research fixture, not runtime/test edits.

Prior G-76 head ae34b1c6508dde5a738240d540c39c9ff6ed6292 passed CI run 46460032979/job 141993408826, actual tested merge 687a6d7ce9e055f5d800dd5940e67e92d885d680 into base a5648e35ba71a949259a50a898845f66ec834431: 3079 passed, 7 skipped, 5 xfailed, 86 subtests in 225.23s, zero intentional deselections. Completed job/log read. This is the parent publication CI, not the standalone fixture nor the subsequent publication's CI.

## Next question

When a canonical exact-runtime isolated checkout is available and ownership permits, use original compute_all, WarrantRecorder.survival_cycle, and persist over real temporary Writer/Reader owners with these same controls. Confirm actual selected results, full side-table states, timestamps, and the original conflict verdicts (do not substitute the fixed scores). Keep existing recorded WarrantPass boot boundary, search for actual persisted-table consumers before assigning downstream significance, and distinguish direct invocation from live activation. G-74/G-75 remain OPEN. No production edits, flag changes or new numbered section; active Work §200 and other workers' markers are preserved.
