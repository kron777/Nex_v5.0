# The production beliefs Writer does not forward `transaction()`

**Snapshot:** `main` `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

**Branch:** `claude/tagging-writer-transaction-contract`.

**Scope:** Phase 0 investigation; test and documentation only. No runtime, flag, schema or live-state change.

**Evidence labels:**
- SRC: source inspection at the snapshot.
- TEST: the new characterization file, run locally.
- CI: exact-head run, recorded in the PR.
- RUNTIME: none. Host state, the deployed revision and live frequency are UNKNOWN.

## 1. Finding

Production boot replaces `writers["beliefs"]` with `TaggingBeliefWriter(Writer(...))`:
- `run.py:163-164`, before `build_world_model()` at `run.py:301`;
- `gui/server.py:975-976`, before `build_world_model()` at `gui/server.py:1018`.

The wrapper (`theory_x/tag_protocol/writer_wrapper.py`) defines `write`, `write_many`, `write_many_with_counts`, `queue_depth`, `close` and `start`. It has no `transaction`, no `submit` and no `__getattr__` fallback. (SRC; TEST `test_wrapper_surface_lacks_exactly_submit_and_transaction`.)

Three production callers call `transaction()` on that object:

| Caller | Call | Reached from | What happens on the wrapper | Terminal effect lost |
|---|---|---|---|---|
| `BeliefPromoter.corroborate()` | `promotion.py:169` | `PipelineHooks.on_pipeline_event()` (`pipeline_hooks.py:76`) after an A–F pass with magnitude ≥ 0.6 that matches a belief at overlap ≥ 0.7; `WorldConsolidator` (`world_consolidation.py:108`) under `NEX5_WORLD_CONSOLIDATE` | `AttributeError`. Recorded and re-raised; the hook records it again, and the consolidator writes a `_diag` "corroborate fail" line | `corroboration_count` never increments. No corroboration promotion. No corroboration edge. No `record_reinforce()` call, which is its only runtime caller (`promotion.py:182`) |
| `BeliefPromoter.decisive_contradiction()` | `promotion.py:352` | `Harmonizer._apply_synthesis()` (`harmonizer.py:422`), its only runtime caller | `AttributeError`, recorded, returns `False` | No demotion, undo record or opposes edges. See §3 for why this currently hides an older defect |
| `prose_stats.build()` | `prose_stats.py:119` | the SignalToProblem loop, hourly (`signal_to_problem.py:590`) | `AttributeError` caught inside `build()`: warning "prose_stats write error", returns 0 | `token_prose_stats` is never refreshed. See §4 |

Every other `transaction()` caller on the snapshot receives the conversations or dynamic Writer, which is not wrapped:
- `expectations.py:284`, `:491`; `commitments.py:157`, `:345`; `owned_belief.py:84`, `:156`;
- `world_predictions.py:97`; `self_prediction.py:106`;
- `signal_to_problem.py:554` (conversations);
- `decoder_loop.py:250` (dynamic).

`submit()` has no caller outside `substrate/writer.py`. The gap is therefore bounded to the three rows above. (SRC)

**Launcher reach.** The tracked launcher (`nex_keepalive.sh:225`) sets `NEX5_WORLD_CONSOLIDATE=1` and `NEX5_TIER_CLIMB=1`. The second exists to give Tier-6 beliefs enough corroboration shots to cross the 6→5 threshold (`pipeline_hooks.py:52-56`). On the wrapped Writer every one of those shots fails, so both armed flags currently have no promotion effect. (SRC; host values UNKNOWN.)

## 2. How it arose, and why CI did not see it

- The wrapper has existed since `da7ee763` (May 2026).
- On 27 Nov, `84431e7b` ("expose counted Writer batches through wrapper") fixed this same class of gap for `write_many_with_counts`.
- Ten hours later, `d2a5c107` (PR #270) moved `corroborate()` and `decisive_contradiction()` from `Reader` + `write()` onto `transaction()`. **PR #270 was produced in this same Claude session.** Its validation used raw Writers and did not trace the promoter's Writer back to the boot-time object.
- `8d2121d1` then moved `prose_stats.build()` from per-row `write()` onto `transaction()`.
- Before those two commits, all three paths used methods that the wrapper forwards.

On the snapshot, fifteen test files exercise corroboration, promotion, contradiction or prose stats. None constructs `TaggingBeliefWriter`. They all build their consumers on a raw `Writer`, which is why a green CI passed this. (SRC, by `grep` over `tests/`.)

**Pattern.** A hand-maintained partial proxy sits in front of the canonical beliefs Writer. Each new Writer method needs a matching wrapper method, and tests that bypass the wrapper cannot see when one is missing. The first test in the new file pins the current surface difference, so any future change to it is visible.

## 3. One boundary past the demotion: a defect the failure is masking

`Harmonizer._apply_synthesis()` first retires both originals: `UPDATE ... SET tier = 8, locked = 0 ...` with the content prefixed `[RETIRED] ` (`harmonizer.py:407-412`). It then calls `decisive_contradiction(belief_id_b)`.

That method computes `min(7, current + 2)`. For a tier-8 belief that is 7. A committed demotion therefore moves the just-retired belief **back** to tier 7. Tier 7 is inside the pools that exclude retired rows:
- `tier < 8`: Fountain own-content pools, residue, self-narrative, sraddha;
- `tier <= 7`: PipelineHooks, edge generator.

The behaviour is older than #270. The pre-#270 `decisive_contradiction()` had the same arithmetic, and its `write()` went through the wrapper. Since #270 the wrapper failure has kept retired beliefs retired by accident.

**Evidence:** SRC, plus TEST `test_synthesis_retirement_survives_only_because_the_demotion_fails`. With the raw arm, b ends at tier 7 still carrying `[RETIRED] `; with the wrapped arm it stays at 8.

**Consequence for any fix:** forwarding `transaction()` alone would bring this un-retirement back.

## 4. Prose stats: a two-phase effect

Before `8d2121d1`, rebuilds succeeded through the wrapper, so a host table populated before that revision may still hold rows. Rebuilds then stop.

`prose_cap_count()` (`prose_stats.py:128-160`) answers from the existing rows until they are older than `STALE_SECONDS` (7 days):
- **Phase 1 (rows still fresh):** a token that first appeared in prose after the last successful rebuild scores 0. That is below `PROSE_CAP_FLOOR`, so `_entity_has_substance()` rejects it as a vague bare word (`signal_to_problem.py:216-221`, `:454-455`).
- **Phase 2 (rows stale, or table empty):** it returns `None`, and the corpus check is skipped (list-only behaviour).

On a fresh store the table stays empty, so only Phase 2 applies. TEST `test_prose_stats_build_through_wrapper_leaves_the_corpus_check_unanswered` shows:
- wrapped arm: `(built, stored, answer) == (0, 0, None)`;
- raw arm: the token is counted and the check answers.

Whether a host table exists, and how old its rows are, is UNKNOWN.

## 5. Observability side effect

`corroborate()` records the failure at ERROR level with a full traceback, and PipelineHooks records it again. `errors.record()` sends WARNING+ events to `logs/errors.log` (2 MB × 5 rotation, `errors.py:39-42`) and to the WARNING+ ring. That ring has no runtime cognitive consumer; only tests and reports read it.

At a high failure rate these records can push other errors out of the log rotation and the ring. Frequency is UNKNOWN.

## 6. Tests and mutations

**File:** `tests/test_tagging_writer_transaction_contract.py`, 11 tests.
- Real `Writer` and `Reader` on fresh temporary stores, one per condition, with `NEX5_INTAKE_RESONANCE_OFF=1` (the launcher's value).
- The real wrapper, constructed as `run.py` does.
- The real `BeliefPromoter`, `ProvenanceErosion`, `PipelineHooks`, `Harmonizer` and `prose_stats`. No mocks.
- Each behaviour has a raw-Writer positive control and a wrapped arm.

| Mutation (temporary, reverted) | Caught by |
|---|---|
| M1: the wrapper forwards `transaction()` | 6 failures: the surface census and all five wrapped arms |
| M2: the wrapper gains a `__getattr__` fallback | the same 6 |
| M3: `corroborate()` adds 0 instead of 1 | the raw arms of the corroborate and PipelineHooks tests |
| M4: PipelineHooks stops catching corroborate errors | the wrapped hook arm |
| M5: `decisive_contradiction()` demotes by 1 | its raw arm |
| M6: `prose_stats.build()` upserts via `write_many` | its wrapped arm |
| M7: demotion never raises a tier above its current value | the raw synthesis arm only |

The full-baseline and exact-head CI results are recorded in the PR.

## 7. Not established

- The revision the host runs, and therefore whether production is affected now.
- Live corroboration, contradiction and rebuild frequency, and the current `token_prose_stats` age.
- The intended semantics of `decisive_contradiction()` on a tier-8 belief. Retirement and demotion use one tier scale, but no specification has been located that says which wins.
- Whether tag injection should apply inside a transaction callback. Today no beliefs INSERT happens inside one, and `write_many` already passes through untagged.

## 8. Decisions for the founder (no runtime change made)

1. **Restore the three paths?** The smallest candidate is a `transaction()` method on the wrapper that delegates to the inner Writer. Behavioural effect: corroboration, promotion, reinforcement, contradiction demotion and prose-stats rebuilds start committing again on the wrapped Writer.
2. **Decide §3 first, or together with 1.** Should `decisive_contradiction()` leave a tier-8 (retired) belief unchanged, or should `_apply_synthesis()` stop calling it after retiring? Without this decision, fix 1 brings back un-retirement.
3. **Explicit or open-ended forwarding.** Forward named methods only (today's pattern), or add a guarded `__getattr__` fallback? A fallback closes the class of gap, but it also forwards any future method without review, including ones that might bypass tagging.
4. **Read-only host checks** (founder or host operator only):
   - the deployed revision;
   - `logs/errors.log` for `object has no attribute 'transaction'`;
   - `/tmp/nex5_worldconsol.log` for `corroborate fail`;
   - `SELECT MAX(updated_at) FROM token_prose_stats`;
   - the latest `"event": "corroboration"` entry in `beliefs.promotion_log`.
