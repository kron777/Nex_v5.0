# The production beliefs Writer does not forward `transaction()`

**Snapshot:** `main` `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

**Branch:** `claude/tagging-writer-transaction-contract`.

**Scope:** Phase 0 investigation; test and documentation only. No runtime, flag, schema or live-state change.

**Where the documentation lives:** the G-77 status correction for `INDEX.md`, its Claude mirror, the backlog and the portable manual is carried by the docs channel (PR #502, stacked on #476), which keeps INDEX and the mirror byte-identical. This PR carries only the tests and this note, so the two channels do not conflict.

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

**File:** `tests/test_tagging_writer_transaction_contract.py`, 14 test cases at PR head `821d0be5`:
- the 11 original cases;
- the founder's factory test (`b2be201a`): the real `build_world_model()`, its hook registered on `dynamic_state`, bounded worker shutdown;
- a static boot-order pin, two cases: `run.py::main` and `gui/server.py::build_state` install the wrapper before `build_world_model()`.

All cases use the real `Writer`, `Reader`, wrapper, `BeliefPromoter`, `ProvenanceErosion`, `PipelineHooks`, `Harmonizer` and `prose_stats` on fresh temporary stores. Each behaviour has a raw-Writer positive control and a wrapped arm.

Mutation matrix: 13 temporary mutations, each applied alone, the file run, and the mutation reverted.

| Mutation | Killed |
|---|---|
| M1 wrapper forwards `transaction()` | the census, all five wrapped arms and the factory test |
| M2 wrapper gains `__getattr__` | the same 7 |
| M3 `corroborate()` adds 0 | the raw corroborate arm and the raw hook arm |
| M4 hook stops catching | the wrapped hook arm and the factory test |
| M5 contradiction demotes by 1 | the raw contradiction arm |
| M6 prose stats upserts via `write_many` | the wrapped prose arm |
| M7 demotion never raises a tier | the raw synthesis arm |
| M8 prose cap/lower counts swapped | the raw prose arm |
| M9 `corroborate()` swallows its error | the wrapped corroborate arm |
| M10 contradiction re-raises | the wrapped contradiction and wrapped synthesis arms |
| M11 factory hands the promoter the raw inner Writer | the factory test |
| M12 `run.py` stops installing the wrapper | the boot pin `[run.py-main]` |
| M13 `build_state()` stops installing the wrapper | the boot pin `[gui/server.py-build_state]` |

**Reading the matrix.**
- Every test case is killed by at least one mutation.
- Every wrapped arm has an independent killer (M4, M6, M9 or M10), not only the fix mutations M1/M2.
- The census is deliberately killed only by M1/M2: it is a surface pin.
- On `b2be201a`, M12 and M13 survived all 12 cases. Removing the wrapper from boot would have left the file green while it no longer described production. The boot pin closes that gap.

**Local same-environment baseline** (container without the cached embedding model):
- **`821d0be5`:** 3,064 passed, 29 failed, 7 skipped, 5 xfailed; mind map OK.
- **Untouched `origin/main` `b0b1171d`:** 3,050 passed and the same 29 failures by node id. Those 29 are the embedding-dependent semantic tests.
- **Difference:** only the 14 G-77 cases.

CI on `2568ea82` and `b2be201a` passed: 3,090 and 3,091 passed respectively.

## 6a. Adversarial review of the candidate fix (experiment only; nothing committed)

Experiments were run against a scratch worktree carrying an uncommitted delegating `transaction()`.

1. **Writer parity:** identical behaviour raw versus wrapped (18/18 experiments) for:
   - commit and return value;
   - rollback with identical propagation of `RuntimeError`, `sqlite3.IntegrityError` and a `BaseException` subclass;
   - the inner error-channel record;
   - `TypeError` for a non-callable;
   - `RuntimeError` on a closed Writer.
2. **Tagging and intake probe:** a beliefs `INSERT` inside a transaction callback bypasses tag injection and the intake probe; the same row via `write()` is tagged. A trace of every statement inside the three production callbacks found no beliefs `INSERT`, only `SELECT`, `UPDATE` and `INSERT INTO token_prose_stats`. So the current callers are unaffected. The bypass is a contract property for future callers; `write_many`/`write_many_with_counts` already have it.
3. **Instrumentation:** yes. A callback receives the raw `sqlite3` connection, and the wrapper cannot observe statements inside it.
4. **Tier-8:** not preserved. With the candidate, synthesis moves the retired belief b from tier 8 to tier 7, still prefixed `[RETIRED] ` (§3).
5. **Rollback through a production caller:** a trigger aborting the corroboration `UPDATE` propagates `IntegrityError` from `corroborate()` and leaves the count unchanged; PipelineHooks catches it. This is an experiment, not a committed test. A repair PR should commit rollback and propagation tests through the wrapper.
6. **Concurrency and nesting:**
   - the existing raw-Writer atomicity suite passes 8/8 through the delegating wrapper, versus 5 of 8 failing through today's wrapper;
   - a nested same-Writer call deadlocks identically raw and wrapped;
   - a nested `BEGIN` raises and rolls back identically;
   - no current caller nests.

## 6b. Tier-8 interaction: independent history

- The retire-then-contradict sequence is in the first Phase-4 commit `aa0e4d56` (23 April 2026), together with `min(7, current + 2)`.
- The `decisive_contradiction()` docstring says "or discard if already at Tier 7"; no discard is implemented.
- Between April and #270 (27 November) the un-retirement would have committed through the wrapper's `write()`. Since #270 it is masked.
- This is a separate, older interaction. It is recorded here only because it decides what fixing G-77 would do.

## 6c. Related observations (separate from G-77)

- **The wrapper's surface grew reactively:**
  - `write_many` at creation (`da7ee763`, May);
  - `write_many_with_counts` on 27 Nov (`84431e7b`);
  - `close`/`start` on 28 Nov (#370, `88df7413`);
  - `transaction` still missing.
- The wrapper docstring says "All other Writer API methods are delegated unchanged"; that is not true.
- `theory_x/stage_warrant/recorder.py:69-79` says the wrapper lacks `write_many` and falls back to sequential writes. The wrapper has had `write_many` since `da7ee763`, so that fallback is dead in production.
- `gui/server.py:806` and `run.py:132` reach through the private `_inner` attribute during shutdown.
- No other production proxy or `__getattr__` delegator exists. Boot installs `TaggingBeliefWriter` at two sites. No consumer outside `substrate` reads Writer private attributes.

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
