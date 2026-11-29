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

## 4. Metacognition: the prompt wire is now source-closed; model effect is not

The active GUI chat route calls `state.metacognition.tick()`, then immediately calls `format_for_prompt()`. When that method returns non-empty text, the route appends it to `belief_text`. The later INSIDE voice-prompt builder includes `belief_text` under “Your interior right now”, and sends the assembled `voice_prompt` through the normal VoiceClient request path.

The source-level chain is therefore established:

```text
api_chat
  -> Metacognition.tick()
  -> refresh/read recent unresolved event cache
  -> format_for_prompt()
  -> append non-empty self-observation to belief_text
  -> INSIDE voice_prompt
  -> VoiceClient request
```

The output is conditional. `format_for_prompt()` returns empty when there is no recent unresolved event. The observer also contains separately flagged/dark detectors; their source existence does not mean they are active. The GUI route itself checks only whether the resulting string is non-empty before injection.

Tests cover mechanism behaviour, event persistence, formatting after a detected event, and a same-tick goal-drift event becoming available to `format_for_prompt()`. The inspected `tests/test_gui.py` contains no metacognition-specific assertion, so the full route-to-VoiceClient injection is source-traced but not directly characterized at the GUI boundary.

Evidence classification:
- **Invoked:** established on the inspected chat route.
- **Output retained:** recent event cache is refreshed/read; formatter returns a bounded text cue when an unresolved event exists.
- **Consumed:** established; non-empty cue is appended to `belief_text` and included in the INSIDE prompt.
- **Conditionally eligible:** only when the metacognition object exists and formatter returns non-empty text; individual detector flags further constrain which event types can be produced.
- **Model conditioning / behavioural benefit:** not established. Prompt inclusion is not proof that the model attends to the cue or that it improves responses.
- **Replicated behavioural effect:** not measured.

The next bounded step is a route-level test with a deterministic metacognition event and captured VoiceClient payload, asserting exact role/location and one injection. It should not claim model uptake. No runtime change is needed to close the source trace.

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


## 2A. Snapshot-writer cadence: the source call chain is closed, and the cadence comment is imprecise

A follow-up trace closes the previously open producer/consumer chain. `run.py` constructs `StateSnapshotWriter`, attaches the mode state, and passes it to `build_fountain()`. `build_fountain()` closes over the writer in the Fountain worker loop. After each call to `generator.generate()`, the loop calls `snapshot_writer.write_snapshot()` when a writer is present, unless shutdown is observed before that point. `FountainGenerator._generate()` returns `None` when readiness is below threshold, but the loop still reaches the snapshot call. Thus the normal source path is **after each active Fountain generation attempt/tick**, not only after a successful Fountain fire as the class/module docstrings state.

The writer also registers a SIGTERM handler and an `atexit` callback at construction. The signal handler writes a final snapshot and restores/re-raises SIGTERM; the atexit callback is a separate best-effort exit path. `write_snapshot()` itself returns `False` on failure and logs a warning; the Fountain loop ignores that boolean. The write uses a `.tmp` file followed by replacement, avoiding a partially written target file, but it does not surface failure to the caller.

This establishes source wiring and call frequency semantics, not successful writes or freshness on the live host. No runtime snapshot file, live process or signal path was inspected. No test in this pass verifies the exact worker cadence or failed-write visibility. The next bounded step is a deterministic test of the Fountain loop with a fake generator returning `None` and a recording snapshot writer, plus a failed-write return case. Keep it test-only; do not alter snapshot policy or lifecycle without authority.


## 7. SelfMindView's two continuity paths and the attention-history contract

A follow-up source trace separates two consumers of the same SelfMindView object:

- The chat route calls `current_summary()`, which computes `current_state()` from live database reads and appends a short deterministic summary to `belief_text`. It does not read the periodic `self_mind_snapshots` table.
- `run.py` assigns the same SelfMindView instance to `metacognition._smv`. Metacognition uses `aspect_history()` to inspect persisted snapshots for historical drift signals.

The internal `intentions` aspect reads the latest open problem and active drive from the conversations database; it does not parse the human sentence. The model-facing summary reports only a problem ID (not title), drive theme and summary counts, rather than the full intention sample. SelfMindView is internal-state context, not Sentence Code.

A source-level mismatch was found in the historical path. The snapshot writer stores `current_themes_json`, and Metacognition's attention-groove detector parses that field. The real `aspect_history("attention")` SQL projection omits it. Because the detector defaults a missing field to `[]`, the real reader supplies empty sets and the recurring-theme overlap condition cannot fire. The uncertainty projection does include `open_problem_count`, which its consumer reads correctly.

The existing tests cover beliefs and uncertainty history, but not this attention reader/consumer contract. Draft test-only PR #488 characterizes the omission and demonstrates that the detector condition is reachable when the expected field is supplied. Latest head `5d545085603f6607a5e2b33bce25803ca683e879`, workflow `46274342458`: **3,080 passed, 7 skipped, 5 xfailed, 86 subtests passed**; sandbox and baseline passed. See `research/NEX_SELFMINDVIEW_METACOGNITION_HISTORY_CONTRACT_2026-11-29.md`.

**Method lesson:** verify producer → stored field → projection → actual consumer. A persisted field can silently disappear at an intermediate reader, especially when the consumer uses a default value rather than raising. No runtime fix or policy change is selected; preserve Phase 0 / Gate 0.


## 8. ProblemMemory is a separate raw-sentence context path

The GUI route calls `ProblemMemory.find_matching(prompt)` and injects the first qualifying open problem's title, description, plan and observations. The matcher requires at least two shared content words; because open problems are returned most-recently-touched first and the matcher preserves order, the route selects the first recent qualifying match rather than ranking by overlap score. Module tests cover the lexical matcher; the inspected GUI tests do not cover route injection.

This path is distinct from SelfMindView's internal current problem/drive projection and from ToolCaller. ToolCaller still receives the raw sentence and does not consume ProblemMemory output or assembled faculty context. ProblemMemory supplies retrieval context, not a typed operation. It is not Sentence Code.


## 9. ProblemMemory consumer fan-out is not a single sentence parser

The shared ProblemMemory object is a persistent open-problem ledger. The chat route uses raw-sentence lexical matching and injects the first recency-ordered match. TimeFetch uses the same matcher as a `gap` candidate source; Throw-Net and VoiceEngine call `TimeFetch.run()`. Fountain separately uses `select_for_injection()` to surface a self-posed question and can write an observation back. CounterfactualNode receives TimeFetch but its current `_process_one()` calls only `fetch_from_beliefs()`, not the ProblemMemory branch.

Throw-Net's `ThoughtPacket` is a typed candidate-belief admission object passed to CoherenceGate, not an external operation. The 13 chat slots, ProblemMemory, SelfMindView, Metacognition and ToolCaller remain separate paths. They do not form a verified shared Sentence Code.
