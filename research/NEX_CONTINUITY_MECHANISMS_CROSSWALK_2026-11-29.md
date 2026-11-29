# NEX continuity mechanisms — restart resumption, interoception and metacognition
29 November 2026

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.
**Paths inspected:** `run.py`, `theory_x/memory/resumption.py`, `theory_x/memory/snapshot_writer.py`, `theory_x/stage1_sense/internal/interoception.py`, `theory_x/stage4_membrane/self_model.py`, `theory_x/stage9_metacognition/metacognition.py`, `gui/server.py`, and the corresponding resumption/metacognition tests.
**Disposition:** bounded source trace. No runtime or test changes, no flags/host state changed, no behavioural experiment.

## 1. These are three different temporal contracts

Do not collapse “continuity” into a single memory mechanism:

| Mechanism | Temporal scope | Primary information | What its role is not |
|---|---|---|---|
| ResumptionSeeder | process restart / one boot | selected prior belief IDs and pending hypothesis probes from the last state snapshot | not live conversation history or a general sentence parser |
| Interoception → SelfModel | periodically sampled internal state, read on demand | belief count, tier distribution, locked count | not episodic recollection or user-intent decoding |
| Metacognition | per-chat-turn observer/tick | self-pattern / metacognitive state | a tick is not by itself proof of prompt contribution or model uptake |

These paths should be traced and tested separately, including how they hand information to one another (or do not).

## 2. Restart resumption: replay selected existing signals, then consume the snapshot

`run.py` constructs `ResumptionSeeder` and calls `run()` during startup. The seeder reads the prior state snapshot; if it is missing or already marked consumed, the pass stops. Otherwise it:
- promotes the selected recent-belief rows referenced by the snapshot so they become visible again in the current recency window;
- returns listed pending hypothesis probes to pending status and refreshes their ask timing;
- marks the snapshot consumed by `resumption_seeder` with a consumption timestamp.

The relevant tests are in `tests/test_resumption_one_pen.py`. They cover one-shot consumption/idempotence and the selected belief/probe changes. This is a deliberately narrow restart bridge: it re-issues references to existing substrate items; it does not reconstruct belief text or fabricate a new history.

`run.py` also constructs the snapshot-writer component and passes it into Fountain construction. The writer module describes the persisted state snapshot and its fields. In this bounded trace, the exact production call that refreshes the snapshot after each fire/shutdown was not fully closed from producer to consumer; treat snapshot-write cadence and lifecycle as **not fully verified here**. The startup read/consume path is source-visible, but do not infer the writer runs at every intended event simply because it is constructed and injected.

## 3. Interoception: sensor snapshot, not a second memory store

The Stage-1 internal interoception producer records an internal stream named `internal.interoception` from belief-substrate measures. The payload includes belief population/tier counts and locked-belief count. Stage-4 `SelfModel.snapshot()` reads the latest payload for that stream via its sense reader; `format_self_state()` converts the values into a short “Belief graph” line for INSIDE chat context.

This forms a clear data path:

```text
belief substrate
  -> Stage-1 internal.interoception observation
  -> sense_events / latest internal.interoception payload
  -> SelfModel.snapshot()
  -> format_self_state()
  -> INSIDE route belief_text / voice prompt
```

This is a live internal-state description, not a recalled conversation and not a representation of what the user is asking NEX to do. It is read from the latest recorded sensor event; therefore its timestamp/freshness depends on the upstream feed. Do not call it instantaneous without checking the producer cadence and payload timestamp.

## 4. Metacognition: invocation and effect must remain separate

The active GUI chat route calls `state.metacognition.tick()` on the per-chat path. The Metacognition class has its own state and observer methods, and its tests check its mechanism/state behaviour. The presence of this per-turn tick proves invocation on the inspected route; it does not on its own prove:
- that every metacognitive output is retained;
- that a named field is inserted into the voice prompt;
- that the model uses that information;
- that it changes the response in a beneficial or repeatable way.

The next trace must close the post-`tick()` call path: does the route read `format_for_prompt()`, `state()`, or another output; where is that string placed; what conditions suppress it; and which test exercises the complete GUI-to-VoiceClient boundary? Until then classify the metacognition route as **invoked; downstream consumption/effect not fully established by this bounded trace**. Do not overstate it as a prompt wire.

## 5. Practical continuity distinction

These three forms can complement each other without being interchangeable:
- restart resumption reactivates selected, already existing substrate records after a process boundary;
- interoception gives a recent measured view of current internal substrate state;
- metacognition observes patterns in NEX's own operation across chat turns.

Dialogue history, WorkingMemory, SelfMindView and affective carry remain separate mechanisms with different stores and gates. A continuity claim should identify which one is meant and which user-facing consumer reads it.

## 6. Next bounded research steps

1. Close the snapshot-writer call chain from construction through write trigger, persistence fields and next-boot consumption. Confirm cadence and failure behaviour, rather than assuming every Fountain fire updates it.
2. Close metacognition's post-tick path to prompt, telemetry or other consumers; check whether its test covers the real chat route or only the mechanism.
3. Confirm the actual Stage-1 interoception adapter cadence and timestamp propagation; then characterize the age of the SelfModel line at the point of prompt assembly.
4. Keep the causal-participation ladder from §78: invocation is not consumption; consumption is not model conditioning; model conditioning is not behavioural benefit.
5. Do not unify these mechanisms into a new continuity store or change runtime under Phase 0/Gate 0.

**Boundaries:** no frozen register, roadmap, runtime code, tests, flags, DB, host state, Mind Map, action authority or execution path changed.
