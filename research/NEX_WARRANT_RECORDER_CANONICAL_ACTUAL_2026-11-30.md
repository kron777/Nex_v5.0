# Actual Warrant Recorder summaries and original Scorer inputs

30 November 2026. Phase 0 / Gate 0 pending. An unnumbered canonical follow-through to G-54/G-75, preserving the completed extracted model and SQL selection/persistence studies.

## Finding

The original Recorder successfully persisted two use-day rows and a summary with `days=2`. The original Scorer then reported target sustain-days **2 → 0 → 2** as only the two explicitly supplied raw retrieval rows were removed and restored. The actual Recorder summary and cursor stayed unchanged through those three score calculations. A higher-ID identity-block row remained stored and excluded throughout.

This relation was executed once each by author, root and independent reviewer using the unchanged frozen instrument on exact #505. The first original `WarrantRecorder.use_cycle()` returned 2; a second call on the same unchanged object and stores returned 0 without writes. Three separate original `compute_all()` calls consumed actual canonical storage.

| Observation on one retained state | Eligible fixture raw rows | Actual Recorder summary | Actual retrieval cursor | Target Scorer sustain-days | Sustain component |
|---|---:|---:|---:|---:|---:|
| Raw inputs present after both use cycles | 2 | 2 | 2.0 | 2 | 0.3562071871080222 |
| Only those exact raw inputs removed | 0 | 2 | 2.0 | 0 | 0.0 |
| Exact complete raw inputs restored | 2 | 2 | 2.0 | 2 | 0.3562071871080222 |

No retention process was invoked. Removing the two fixture rows is an explicit temporary-data control. These observations do not establish that summaries should replace raw inputs, that a deployed retention process removes them, that a score consumer acts on them, or that either representation violates an approved contract. G-54/G-74/G-75 policy and activation questions remain open.

## Source and execution boundaries

Runtime commit: `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, tree `f5b12c89608784b851fdaff9294eb542c06cf972`. Frozen instrument: `5a522ded0af94a801e5679e934601fa1fa305ad3eb0842cef1458bb4f453907b`. Frozen [protocol](NEX_WARRANT_RECORDER_CANONICAL_NEXT_PROTOCOL_2026-11-30.md): `b52bc8deecd4a205b493ce7c8ef39b7cdc39b0d33889ec65cee86e4854efbf7e`. Both root and independent source approval preceded every actual execution. There was no failed actual attempt or runtime retry in this study.

The Recorder has `use_cycle()` and `survival_cycle()`, not `run_once()`. The separate `WarrantPass.run_once()` computes and persists scores; it was not invoked. The current `TaggingBeliefWriter` does implement `write_many`, despite the Recorder helper's older contrary docstring. The actual fixture passes that original wrapper to the Recorder and observes both original batch delegations to the shared raw Writer. No wrapper method is fabricated or added.

| Producer, reader or alternate path | Measured or inspected boundary |
|---|---|
| Full Fountain retrieval-log producer | Source inspected; two valid stored fixture events and three raw retrieval rows substitute for full Fountain firing. No model/fire runs. |
| Original Recorder use consumer | Two actual calls, all five input classes queried successfully, actual day/summary/cursor writes. |
| Shared canonical owners | Six original Reader/Writer pairs; original tagging wrapper around the shared beliefs Writer. Real initialization and worker closure. |
| Original Scorer | Three actual complete calculations, ten successful original SELECTs each, all 77 complete scores retained. |
| Scorer-only walk-anchor input | Actual empty table/query; no alternate input injected. |
| Recorder diagnostic watcher | Source-located summary/survival-count consumer; not executed. |
| Survival recording, persistence and WarrantPass | Source inspected, not executed. |
| Validator and normal boot | Validator recomputes scores; boot gates Recorder separately. Source inspection only; no activation flag, validator or background loop execution. |

The original [Recorder](https://github.com/kron777/Nex_v5.0/blob/997d8dac1a2272ba2a8219f2a966a1bda84abba8/theory_x/stage_warrant/recorder.py), [Scorer](https://github.com/kron777/Nex_v5.0/blob/997d8dac1a2272ba2a8219f2a966a1bda84abba8/theory_x/stage_warrant/warrant.py) and [wrapper](https://github.com/kron777/Nex_v5.0/blob/997d8dac1a2272ba2a8219f2a966a1bda84abba8/theory_x/tag_protocol/writer_wrapper.py) are pinned in full. Existing [extracted Recorder/Scorer evidence](NEX_WARRANT_RECORDER_SCORER_INPUT_BOUNDARY_2026-11-30.md), [selection/persistence SQL evidence](NEX_WARRANT_SELECTION_PERSISTENCE_SQL_2026-11-30.md) and closed cursor studies are reused without rerunning their matrices. A mandatory downstream persisted-score consumer remains NOT LOCATED in the bounded named search, not proven absent across the repository or external clients.

## Canonical setup and explicit controls

Original `init_all()` creates the six real schemas, migrations and 76 seeded beliefs, with six real initialization Writers. Six new shared Writers then own the study. All initialized rows remain. One explicit unlocked Tier-6 target, confidence 0.70 and branch systems, is stored at `int(setup_time)-8*86400`; an actual locked Tier-1 seed supplies the identity control. These allocate target ID 77 and control ID 1 in every run, with roles established by canonical readback.

Fresh initialization lacks the retrieval-log table. The fixture extracts only the exact three original CREATE table/index literals from `FountainGenerator.__init__` and commits them through the real dynamic Writer. It does not invoke the constructor, its migration/drop path or alter a schema file. All original SQL, source segments and hashes are retained. The Recorder's own six DDL statements execute naturally on its first use call and create its five output tables; no summary/day/cursor row is directly supplied by the fixture.

Two explicitly labelled fixture `fountain_events` rows provide real foreign-key parents, both with NULL anchor IDs. Their declared timestamps are `int(setup_time)-2*86400` and `int(setup_time)-86400`, not elapsed days of execution. Two `own` retrieval rows target A on those distinct days. The final higher-ID `identity_block` row targets L and references the second event. Actual IDs are events 1/2 and retrievals 1/2/3. Rank, nullable boost and every stored field remain in the receipts.

The original retrieval eligibility filter removes identity rows before cursor calculation. Cursor 2.0 therefore names the last eligible row, while identity row 3 stays stored. The unchanged second cycle successfully queries all five source classes and returns zero with no writes. No cursor reset, paging-window, wrap or migration experiment is added.

Both NULL-anchor events remain through all controls, so they cannot supply an alternative anchor-use signal. Edges, lineage, synergizer, arc, snapshot and harmonizer pools remain healthy empty. The real locked seed has no Recorder day/summary row, has sustain-days zero and survival one in all three score results. All 76 seed rows stay unchanged.

## Original writes, reads and clock-qualified scores

The first use cycle performs nine actual BEGIN/COMMIT pairs, ten SELECTs, six CREATE statements, one PRAGMA and four INSERT statements. The two original wrapper batches preserve the raw Writer arguments and returns. Actual stored rows, source-local pairs/cursors, source set iteration order and summary `updated_at` are retained. The public result counts unique collected `(belief, day)` pairs; it is not a generic newly-inserted-row count. Separate canonical readbacks establish the actual inserts.

The second cycle performs ten successful SELECTs and no writes. Its complete logical stores and Recorder state equal the first cycle's completed state. Its new original sampled time is retained even though no write uses it.

Each Scorer call makes ten original SELECTs through its own canonical Readers and real connections. None reads `belief_use_day`, `belief_use_days`, `belief_survival` or `belief_warrant`. Original `compute_all` has no catch masking these query failures; its completed return, complete SQL trace and unchanged complete before/after stores establish this bounded successful read path. All 77 returned scores per call exactly match their source formulas using that call's original captured `now`. No separate synthetic SQL engine supplies the results.

The fixture deletes exactly the two supplied eligible rows using all captured identity fields, with two actual rowcounts of one. It restores both complete rows with their original primary keys and all columns, again observing two rowcounts of one. Both event rows and the excluded identity row remain unchanged. After restoration, every logical table and schema equals the post-Recorder state. Physical database-byte restoration is not claimed.

The source sustain formula is `log1p(days-1)/log1p(6)` for this two-day case. Original clock-dependent survival increases slightly across calculations. Root's complete target Warrant values are `0.36305542842751914`, `0.2383829700043473` and `0.3630555431929664`; the first and final totals are not equal. The oracle retains the original built-in `sum` order, preserving the qualification learned from the G55 instrumentation history. No time patch, tolerance or broad floating-value exclusion is used to manufacture identity.

Setup time, declared historical input times, integer day numbers, original Recorder sample/summary time, three original Scorer times, seed/migration clocks and close durations remain distinct. The actual observed days are 20785/20786 in all three runs. This does not establish elapsed service age, production retention or score expiry.

## Complete execution identities and containment

| Execution | Full raw receipt bytes | SHA-256 |
|---|---:|---|
| Author | 8,595,479 | `b62bd3d6d9cf7459906f102adfe51b9eebfe8cadd1d28c9fdb7d304f1dc834af` |
| Root | 8,582,406 | `70bed8bf856b336bbe4bd91c8574c54bd7db9fa6b4e9c0040822227bc6cdd9e9` |
| Independent | 8,595,480 | `729e7fc283990d72dc9b91aeacd609bef1eca2fa538a3a55ea70f2b5767ee35c` |

All exit zero with empty stderr. Complete subprocess commands and real start/end observations are retained. Each run records 1,798 canonical API calls, 2,969 SQL trace statements and 1,431 connections, including initialization and extensive full-store observers. API totals are 384 writes, four ordinary batches, two counted fixture batches, 1,397 reads and eleven read-one calls. The 33 named pins and 33 imported runtime files have overlap 17 and union 49; every imported file matches exact Git object bytes. Sixty-two distinct runtime functions are profiled.

Twelve real Writer lifecycles close. Fifteen tracked bindings restore by identity; no late connect observer alias, new thread, observer failure or network attempt remains. All 1,101 runtime entries, including ignored paths, and 15 named outside paths remain unchanged. Inherited activation/configuration values are preserved; only the contained data directory is temporarily set and restored. No Flask/session/authentication path runs.

The default error sink is reversibly contained outside the runtime; original diagnostic functions remain. Their original-code counts are zero during the installed profile interval, the final ring is empty and the sink absent. These are distinct observations; the SHA-pinned helper's historical generic execution label proves binding preservation only. The exact helper remains `1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7`.

The first canonical post-close audit verifies 121 logical tables per run. Six main database hashes stay unchanged while twelve real WAL/SHM files appear. Complete temporary-directory equality is false, and those sidecars are retained. Root's three new-runner destination refusals pass before a deliberately missing helper is loaded: existing receipt, new path inside runtime and existing instrument source all exit 3 without creating a workdir or changing protected bytes.

## Independent full review and publication record

The complete author, root and independent receipts remain unequal and preserved. Each full pair has 9,810 original differences, then 3,567 differing leaves after literal runtime/evidence-root mapping. All are individually validated: 3,112 original-clock or declared-age aliases, 415 exact numeric SQL clock renderings, 18 target score values recomputed at their original times, 12 actual Writer-close durations, eight corresponding canonical database hashes and two private Git-pointer hashes. Zero unexplained stable differences remain. The qualified complete normalized digest is `0c7e6c09e55ab7b92a4ac86979b531548c0eb0a21683aea0ebcbbdd9b2664052`; it does not claim raw-byte equality.

The [complete independent review](experiments/warrant_recorder_canonical_actual_2026_11_30/independent-review.md) records the original frozen reviewer, full per-run source/formula checks and all three classified comparisons. Its later canonical audit used exact original `substrate.Reader` only on byte-exact copies: 18 databases, 121 tables per run and 381 successful SELECTs agree with complete closed-store snapshots. All 54 original main/sidecar files stay unchanged during that later audit. This preserves the separate earlier observation that the first post-close audit created twelve sidecars per run.

Recovery review in a new workspace reran the unchanged offline checker with only its output destination redirected. All seven full validation/comparison outputs reproduced byte-for-byte, and all 116 original review-manifest entries plus 29 author archive-plan entries rehashed correctly. No fourth Warrant application execution occurred. Reviewer correction history remains saved: inventory-field and stderr-shape assumptions, typed numeric SQL clock renderings, and one refusal AST locator. These were offline checker corrections, not failed application runs.

The [sealed packet](experiments/warrant_recorder_canonical_actual_2026_11_30/sealed-checkpoint.json) contains six immutable archives, 253 members and 104,293,306 original bytes. Every archive member was read back and compared with its source bytes and hash. The packet retains original stores and sidecars, complete raw receipts, execution logs, protocol/approvals, frozen instrument/helper, complete comparisons, correction history, recovery review and separately recorded earlier G73 cancelled CI.

The current completed G73 publication is `801db2d05bda6497c0a93ff82cbedf815c8acf5e`. Its exact run 46502074037/job142142449352 ended cancelled on actual merge `a55c41dca52a9a7b516e62f4a52ca76acb89dbf8` into `a5648e35ba71a949259a50a898845f66ec834431`, with no final test counts or duration. Root and peer full decoded logs match SHA-256 `1925c3c97f0db6cfaaa0b4f19ba22224239de6bcb06b5b2dfa5815cf16f45990`; cancellation cause remains UNKNOWN from the inspected log. Concurrent G95 publications remain preserved. This workflow result is separate from the three successful standalone Warrant executions and from the last completed passing G55 CI.

The next distinct [G83 canonical protocol](NEX_GROOVE_STILLNESS_CANONICAL_NEXT_PROTOCOL_2026-11-30.md), SHA `54a1bfb9d7f6c5ce76594b7967831424a9342888c90ce52d07465579cbe01fe4`, has root and independent source approval. The historical protocol remains unchanged. Its first approved instrument attempt stopped at the second duplicate fixture insert because the original canonical partial content-uniqueness constraint covers rows with NULL problem_id; component constructors, producer, ticks and guards had not run. The failed preparation is retained by the separate G83 work record. The additive [distinct-sentence ngram protocol v2](NEX_GROOVE_STILLNESS_CANONICAL_PROTOCOL_V2_2026-11-30.md) and corrected instrument received new root/independent source approval. Their separate execution and full evidence review continue; no database constraint or runtime method is changed. The observed missing `sentence_transformers` dependency limits the intended GrooveCheck observation to its original caught-error path; a complete healthy model-backed execution remains OPEN. This Warrant report claims no successful G83 detector/tick/guard result.

The subsequent published parent `60725f7fd4dbeb6eb21eaebcf88bf3e37cbb14fd` has a completed failed CI run `46503484445`, job `142147605794`, on merge `717456b33dcebcba36652b17b42c15012a430c64`. Its result is 1 failed, 3,078 passed, 7 skipped, 5 xfailed and 86 subtests in 253.83 seconds. The one failure is the static-schema scanner interpreting a G73 research trace-matching prefix as a standalone incomplete SELECT. The actual original promotion query is valid. A separately recorded research-only assertion correction and revalidation accompany this publication; no schema guard or production code is changed. The current publication's CI must be read separately.

No production behavior, prompt, schema file, activation flag, frozen specification, policy, phase authority, merge or deployment change is made. Actual host state and external clients remain UNKNOWN.
