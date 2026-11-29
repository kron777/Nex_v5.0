# NEX Architecture Challenge Report — sentence ↔ machine-code synthesis (issue #490)

> **Second-pass corrections:** `research/NEX_ARCHITECTURE_CHALLENGE_SECOND_PASS_2026-11-29.md` §2 corrects claims made below:
> - the unconditional reader count;
> - "only one structured hand-off";
> - "tool outcomes are never verified";
> - the nature of the second feedback path;
> - the commitment consumer.
>
> Its census (`research/NEX_IDENTITY_HANDOFF_CENSUS_2026-11-29.md`) replaces the single C2 invariant with one invariant, one presentation family and four unrelated contracts. Read those corrections before citing this report.

**Date:** 29 November 2026.

**Source snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

**Manual read in full:** `docs/nex manual.txt` on PR #476's head `b1b67d1d` (2,656 lines, 49 supplements).

**Governance check:**
- Founder Sign-Off > Frozen V2.1 > Runtime Truth > Roadmap.
- The S-01–S-25 freeze stands. Phase 0 continues; Gate 0 is not established; Phase 1 is not authorised.
- This pass is research plus one test-only characterization file (`tests/test_chat_turn_lineage_characterization.py`). No runtime code, prompt, flag, schema, threshold, host state or action authority changed.

**Evidence labels** (manual §7):
- **SRC**: source-inspected.
- **TEST**: test-verified locally.
- **CI**: CI-validated at exact head.
- **UNK**: unknown. No runtime or host observation was made.

---

## 0. Headline

1. **NEX holds no representation of what the current human sentence means.** About twenty components each re-read the raw string with their own tokenizer, regex or embedding. Only one hands its reading on as structured data (the membrane's `side`/`register_hint`). Everything else meets as free text in one model prompt, so the LLM is the only integrator. (SRC)

2. **The nearest existing sentence → typed claim → independent verification machine is already in the repository and already armed by the tracked launcher.** It is `theory_x/stage_world/commitments.py`, feeding the Expectations ledger. It parses *NEX's own* "I will … by T" sentences into frozen typed records, checks them against the complete record of the window, adjudicates through a single schema-guarded reconciler, and enforces release authority with a database trigger. It does not parse the human's sentence.
   - **Correction:** manual Supplement 8 and INDEX §82 say this parser has no production caller. It does: `SelfPredictionLoop.tick()` calls it (`theory_x/stage_world/self_prediction.py:1184-1194`), and `tests/test_self_prediction_one_pen.py:101-130` pins the call. (SRC + existing TEST)

3. **The only operation the chat route runs leaves almost no typed trace.**
   - It is chosen by regex from the raw sentence.
   - It is executed as a `(tool_name, kwargs)` pair and returns a five-field `ToolResult`.
   - It is persisted only as the tool's *name* on the reply row, and only when it succeeded. A failed attempt stores NULL, the same as no tool.
   - The opt-in M0.5 trace links sentence row → operation → reply row, but records no operation identity, arguments or result, and lists silent Mind Aspect blocks as "selected". (SRC + new TEST, 4 tests)

4. **Verified outcomes reach later interpretation through two implemented belief-confidence paths** (source-level; host and behavioural effect UNKNOWN):
   - expectation learning → basis-belief confidence → retrieval ranking and prompt;
   - prediction surprise → `surprise_events` → crystallizer confidence for new Fountain beliefs → retrieval (also read by AffectState).

   The second path was added after founder review. Commitment verdicts are adjudicated and can be recorded as affect signals (`event_valence`, `affect_nudges`), but they are not learned into belief confidence, and no enabled interpretation consumer has been identified. The Apramada aspect, which guards "held commitments", reads a different source under the same name. (SRC)

---

## 1. Sentence → machine-operation causal map (actual source path)

`gui/server.py::api_chat` (line numbers at `b0b1171d`):

```
POST /api/chat {"prompt": S}                                    1462-1467
 ├─ [opt-in] trace.input(S) → JSONL sidecar (digest + length only)  1469-1483
 ├─ messages INSERT (role='user', content=S)        ← canonical sentence store   1520-1524
 ├─ READ 1  membrane.route(S): keyword substring → INSIDE/OUTSIDE   1551-1588
 │          → belief_text, register_hint   (the ONE structured hand-off)
 │          classifier: stage4_membrane/classifier.py:59-65
 ├─ READ 2  fallback retriever + ≥2-shared-token filter (no membrane)   1589-1632
 ├─ READ 3  BehaviouralSelfModel (INSIDE only, gated on READ 1)     1642-1662
 ├─ READ 4  ProblemMemory.find_matching(S) → matching[0] text       ~1744
 ├─ READ 5  SelfNarrative ctx current_topic=S[:100]                 ~1849
 ├─ READ 6  ToolCaller.should_use_tool(S)  — regex                  1915
 │    └─ build_tool_kwargs(S) → {"code": "print(expr)"} | {"query": S}   1917
 │    └─ ToolRegistry.execute(name, **kwargs) → ToolResult(tool_name,input,output,success,error)  1918
 │    └─ success → build_tool_prompt() text appended to belief_text      1935-1937
 ├─ register arbitration (explicit > membrane hint > Philosophical)     1952-1970
 ├─ READ 7  FocalSet secondary retrieval(S, limit=10) → WorkingMemory   1984-2000
 ├─ READ 8-10  _is_social(S), gap trigger(S), _is_instruction_query(S)  2049, 2092, 2193
 ├─ READ 11 VoiceEngine substrate path (query=S)                    2210-2240
 ├─ READ 12-13 tag search(S), recent dialogue(S)                    2276, 2341
 ├─ READ 14-19 faculty stances: compassion, compass, upekkha, apramada,
 │            sraddha, affect_carry each read S independently;
 │            virya, prasrabdhi read internal state only            2345-2470
 ├─ _assemble_chat_blocks(13 (kind,text) pairs)  → concatenation    2478-2495
 ├─ voice_prompt = blocks + "Your interior right now:" + belief_text + S   2496-2512
 ├─ VoiceClient.speak → provider user-role message                  2568
 ├─ READ 20 read_provenance(reply, S): MIRROR measure, retry once   2645-2680
 │          ("grounding did not discriminate" — no grounding verdict)
 ├─ messages INSERT (role='nex', content=reply, tool_used=name iff success)  2738-2746
 └─ [opt-in] trace.output                                            2764-2784
```

Downstream of the stored rows, the human sentence is read again only by:
- `commitments.scan()`, and only for admin counterparty *releases* (`commitments.py:334-338`);
- dialogue replay;
- behavioural self-model statistics.

**Where the chain breaks, relies on convention or loses provenance:**

| # | Seam | Evidence |
|---|---|---|
| B1 | No shared parse. READs 1–20 each derive their own reading. Only READ 1 is consumed as structured data (register, BSM gate). | SRC |
| B2 | Selector reads raw text by regex. Mind Aspect outputs never reach `ToolCaller` (already recorded in manual §9). | SRC; TEST `test_chat_calculation_uses_safe_tool_wire` |
| B3 | Operation has no identity, schema version, preconditions, side-effect class or approval. Execution is automatic. | SRC |
| B4 | Operation is not durably recorded: `messages.tool_used` holds the name on success only; arguments and result are never persisted; failure equals NULL. | SRC + TEST (new) |
| B5 | Tool output enters the prompt without source URL or untrusted marker (Supplement 3, PR #474 XFAIL). | CI (#474) |
| B6 | No verification of the operation's effect; the `ToolResult` is reported, not checked. | SRC |
| B7 | Reply grounding is not verified; provenance measures mirroring only. | SRC |
| B8 | Aspect contribution is not recorded: the trace's `selected_order` lists all 13 kinds even when every text is empty. | TEST (new) |

---

## 2. The three most consequential weak or missing contracts (ranked)

### C1 — Turn interpretation and operation contract (highest impact; SRC + TEST)

**What is missing.** There is no per-turn object that says what the sentence was taken to mean and request, and no operation record with identity.

**Consequence.**
- Interpretations cannot disagree visibly. For example, membrane OUTSIDE, ProblemMemory match and compassion distress are never reconciled except inside the model.
- Nothing can join an operation to its sentence, its aspect context or its outcome except the opt-in sidecar, which lacks arguments and results.

**Nearest precedent.** The Commitments/Expectations design already solves this shape of problem for NEX-authored sentences:
- `parse()` → typed `claimed_state` frozen at made;
- origin key `UNIQUE(source, source_row_id, ordinal)`;
- discharge kind `think|speak|uncheckable`;
- `evidence()` requires positive evidence and treats "no opportunity" as unresolved;
- a single adjudicator, with `resolved_by='reconciler'` enforced by `nex_guard`;
- release authority enforced by a trigger.

Any human-sentence operation contract should be measured against this precedent before anything new is designed. Whether the user's Sentence Code is related is UNKNOWN; this report does not claim it is.

### C2 — Origin-identity carriage across hand-offs (cross-cutting; SRC + existing CI + new TEST)

Ten independently found seams share one invariant: an identifier is dropped at a hand-off, and a downstream counter or selector then treats updates as cases.

| Hand-off | Dropped identity | Ref |
|---|---|---|
| sense row → post-F hook | sense_events.id, payload, timestamp | Supp 26, 33 |
| hook/consolidator → `BeliefPromoter.corroborate(id)` | pathway, source row, case | Supp 31, 36 |
| feed poll → sense_events | provider GUID | Supp 35 |
| `web_fetch` result → prompt wrapper | source URL | Supp 3 |
| chat tool execution → durable store | arguments, result, failure | this report |
| faculty assembly → trace | which blocks carried text | this report |
| Phase-40 detector → meta_cognition_events | the condition already reported | #489 (CI) |
| resumption → `beliefs.created_at` | original birth time | Supp 18 |
| Interoception → SelfModel | sample timestamp | Supp 13 |
| SelfMindView history projection → attention detector | `current_themes_json` | G-97, #488 |

The manual's §2 already says a repeated defect suggests a shared invariant. This is that case. The intended policy for each seam remains UNKNOWN. Do not add IDs or deduplication by analogy (manual §2). What is new is the **method**: one identity census across all hand-offs, rather than ten local findings.

### C3 — Verified outcome → later interpretation contract (SRC)

**Implemented loops** (source-level; runtime UNKNOWN):
1. Owned-belief expectations and surprise predictions → `reconcile()` → `_learn()` moves the confidence of basis beliefs (`expectations.py:583-660`, CAS since G-79). `BeliefRetriever` then scores overlap × confidence and orders by `confidence DESC` (`retrieval.py:162-165, 218`), and the prompt renders `[Tier t | conf]` (`retrieval.py:60-75`). A verified outcome therefore changes what later turns retrieve and show.
2. GeniusTagger scores → `quality_synthesis` → `quality_signal.json` → Stage-2 attention multipliers (`NEX5_QUALITY_SYNTH=1`). This is a *quality* loop, not a verified-effect loop.
3. Corroboration → tier promotion → retrieval eligibility (`tier <= 6`). This counts updates, not cases (C2).
4. **Prediction surprise → new belief confidence.** PredictiveSubstrate writes `surprise_events`. The crystallizer calls `surprise_weighting.confidence_for_fire()` under `NEX5_SURPRISE_WEIGHT` (source default `"1"`; the launcher sets 1), at `crystallizer.py:485-494`. That function sets the confidence of each newly crystallized Fountain belief from the latest `surprise_events` row in the preceding 60 seconds (`surprise_weighting.py:49-55`). It reads `surprise_score` and does not filter on prediction type, `surprise_flag` or the fire it is weighting. Retrieval then scores overlap × confidence. AffectState also reads `surprise_events` (`affect_state.py:265`).

   Whether "latest row in a 60-second window, unfiltered" is the intended signal contract is UNKNOWN; this is not a selected fix. The path was reported in founder review on #476 and confirmed against source here.

**Open at the last step:**
- **Commitments.** Verdicts are adjudicated and recorded as affect signals.
  - Every resolution writes `event_valence`; a nonzero valence also writes `affect_nudges` (`expectations.py:466-484`).
  - Commitment valence is admitted under `NEX5_COMMITMENT_VALENCE=1`, which the tracked launcher sets. So this path is live under the launcher configuration, not dead code.
  - Belief confidence never moves for a commitment: `_learn` returns 0 for `producer == 'commitments'` by design ("HARD NEVER", `expectations.py:594-595`).
  - `AffectState` reads the nudge through `mood_nudge()` only under `NEX5_EXPECT_MOOD=1`. The tracked launcher does not set that flag (it sets `NEX5_MOOD`, a different one); the live host value is UNKNOWN.
  - No prompt or per-turn interpretation reader of commitment verdicts was found in `gui/`, `theory_x/stage6_fountain/` or `run.py`.

  Precise conclusion: commitment outcomes are adjudicated and can be recorded as affect signals, but they are not learned into belief confidence and no enabled interpretation consumer has been identified. This sentence was amended after founder review on #491.
- **Tools.** Never verified.

**A name collision hides the most natural aspect consumer.** The Apramada faculty (`theory_x/stage_affect/apramada.py:1-20, 56-80`) exists to flag when a reply is "about to DROP a held commitment". Its "held commitments" are the momentum thread and open problems. It never reads the `commitments` ledger, which records NEX's explicit "I will … by T" statements and their deadlines. Two subsystems use the same word for different things, and the aspect most concerned with commitments never sees the ones she actually stated.

Apramada reading open, near-deadline ledger commitments would be a non-gating interaction: it changes only Apramada's own vigilance cue. It would still be a behavioural change, so it stays a proposal until Gate 0 and authority.

**Epistemic status is not carried to the interpreter.** Storage distinguishes authored, witnessed and received (`affinity_loop.PROVENANCE_BASE`), tier, pending probes and expectation verdicts. The prompt receives only tier, confidence and content.

---

## 3. Answers to questions A–D

### A. Sentence-to-operation bridge

| Q | Answer | Evidence |
|---|---|---|
| 1 | The sentence enters at `api_chat` (`gui/server.py:1465`). It is stored verbatim in `messages` (`1520-1524`). Its first machine-readable derivation is the membrane enum `INSIDE/OUTSIDE` (`classifier.py:59-65`). The only machine-operation representation is `ToolCaller`'s regex choice plus kwargs (`tool_caller.py:68-104`). | SRC |
| 2 | **No.** Sentence → interpretation is fragmented across about twenty readers; Mind Aspects → operation has no edge; there is no validation beyond regex and AST allowlists; approval is absent (auto-execute); execution is `ToolRegistry.execute`; the observed result is `ToolResult` → prompt text, with no independent verification. | SRC + TEST |
| 3 | Breaks B1–B8 above. The most implicit convention is that every component re-tokenizes the raw string. Provenance is lost at B4, B5 and B8. | SRC + TEST |
| 4 | **Yes, structurally, without a second store.** The M0.5 sidecar already joins the stored user row ID, the operation event and the stored reply row ID in one parent-linked graph, holding digests rather than text (new test 1). It lacks: operation identity, argument and result digests, a contributing-vs-silent aspect record, and any verification event. Extending that contract would need authority. It is default-OFF and its host use is unauthorised. | TEST (new) |
| 5 | **Smallest missing contract:** a per-turn *interpretation record*, extending the existing trace schema `nex_causal_trace/v1` rather than adding a store. It would list the readings that were consumed (membrane side, matched problem ID, selected tool and argument digest, contributing block kinds) under the turn's trace ID. This is a proposal requiring authority, not an implementation. | proposal |

### B. Emergence and cognitive integration

| Q | Answer | Evidence |
|---|---|---|
| 6 | Mostly **side by side**. Real couplings are same-turn function reads: compass ← amoha and affliction detectors; virya ← `upekkha.equanimity_read`; prasrabdhi ← virya helpers; upekkha and affect_carry ← `compassion.distress_salience`. No aspect consumes another's persisted output on the chat path. Integration is prompt co-presence. | SRC (import census) |
| 7 | **Safe locus:** conditioning an aspect's *own* interpretive output on another's read value. This already exists: upekkha suppresses its own cue when care is warranted. That changes what an aspect says, not whether anything may act. The clearest unbuilt instance is Apramada reading the commitments ledger (C3). **Unsafe:** any reading used as an eligibility input to tool selection, execution or another aspect's admission. Record such conditioning as a trace edge (`conditioned_on`), never as a gate. | SRC + design boundary (manual §4) |
| 8 | See C3. **Implemented:** expectation learning → belief confidence → retrieval and prompt; prediction surprise → crystallizer confidence → retrieval (unfiltered latest-row contract open); quality synthesis → attention; corroboration → tier. **Partial:** commitment outcome → `event_valence`/`affect_nudges` (launcher-armed), but no interpretation consumer, and the mood reader is behind `NEX5_EXPECT_MOOD`, which the launcher does not set. **Open:** tool verification. | SRC |
| 9 | Data-driven relationship detectors exist: Harmonizer and Synergizer `belief_edges`, NovelAssociation, WorldConsolidator clusters, Metacognition groove and drift, predictive surprise. They reach interpretation through spreading activation, which labels neighbours `TENSION/BRIDGE/SUPPORT/REFINE` in the prompt (`retrieval.py:247-307`, `60-75`). They are inspectable (edge tables) and testable with deterministic embedding seams (PR #486 pattern). `_epistemic_temperature` is computed and attached to every retrieved belief but not rendered on the chat path. | SRC |
| 10 | **Conceptual only.** `MIND_MAP.yaml` declares 12 property→role constraints, one hard dependency (`p9→p8`) and one undetermined pair. There are no faculty→faculty runtime edges. Runtime couplings such as compass→detectors appear only as free-text node notes (G-95/#366). Map placement carries no causal authority, and the validator plus `tests/test_mind_map_policy.py` enforce that. | SRC |

### C. Continuity, memory and self-model

| Q | Answer | Evidence |
|---|---|---|
| 11 | **Persistent across restart:** messages; beliefs; belief_edges; commitments and expectations; meta_cognition_events; self_mind_snapshots; self_downtime; identity rows; restart JSON (consumed once). **Process-only:** `_working_memory_by_session`; FocalSet; compass and detector reads. **Reconstructed per turn:** `SelfMindView.current_summary`, SelfModel snapshot, dialogue replay. The manual's Supplements 12–24 detail the stores; nothing here contradicts them. | SRC |
| 12 | **In storage, partly:** authored, witnessed or received (`PROVENANCE_BASE`); tier; probe pending or answered (hypothesis); expectation confirmed, violated or unresolved (verified observation). **At the interpreter, no:** the prompt shows `[Tier | conf]` and content only, so NEX cannot tell a remembered fact from an open hypothesis in what it reads. | SRC |
| 13 | **Grounded:** Phase-40 detectors read persisted snapshot counts (SelfMindView). **Distorted by write cadence:**<br>• `format_for_prompt()` surfaces only `recent[0]` by `created_at` (`metacognition.py:369-399`, `332-340`).<br>• Unchanged conditions are re-written every tick (#489, CI green at `064e6d84`, run 46277028821).<br>• Events resolve only through `decay()` staleness.<br>So a persistent condition can monopolise the one self-observation slot.<br>• Meanwhile `attention_groove` cannot fire through the real reader (G-97, #488 CI green).<br>The salience re-ranker that already exists, `NEX5_SALIENT_SELF_OBS`, is default-off; do not build another. | SRC + CI |
| 14 | A deterministic Phase 0 test can show only that continuity **changes a decision-relevant input**: paired fixtures with and without one continuity source, asserting a deterministic consumer decision such as retrieval ranking, ProblemMemory match or the INSIDE route. "Improves interpretation" needs a pre-registered behavioural metric under Gate 0 authority (Phase 1). Do not claim improvement from stored volume. | method |

### D. Research and engineering method

| Q | Answer |
|---|---|
| 15 | **Not yet studied:** *fan-out parsing* (one sentence, about twenty independent readers, one structured hand-off) and the *claim-verification architecture* (Expectations ledger) as the template for the sentence/code goal. Also unstudied: the epistemic-status boundary at the prompt. |
| 16 | **Most likely hidden mismatch:** commitment outcome → interpretation. The machinery is complete and launcher-armed, and its verdicts reach affect records, yet no enabled interpretation consumer has been identified; and the Apramada aspect that guards "held commitments" reads a different source under the same name (C3). Runner-up: trace `selected_order` versus actual contribution (now pinned by a test). |
| 17 | **Strongest hypothesis H1:** "NEX has no representation of the meaning of the current human sentence; synthesis is deferred to the LLM." Already partially falsified: membrane `side`/`register_hint` is one structured hand-off. The falsifier for the rest: find any consumer that receives another component's reading of the current sentence as structured input. The census in §1 found none; the new tests pin the operation and aspect-record half. |
| 18 | Method improvements (§6 M4–M9): a census tool per invariant (threads, as in #475; identity; raw-text readers; flag readers, which found no armed-but-unread flags); whole-tree symbol search plus mocked-call test search before writing "no caller"; INDEX self-consistency checks; separate finding-ID ranges for concurrent AIs. |
| 19 | See §6. |

---

## 4. One falsifiable experiment or test per hypothesis

| H | Statement | Smallest deterministic test | Status |
|---|---|---|---|
| H1 | The opt-in trace can link sentence row → operation → reply row, but records no operation identity, arguments or result, and cannot tell silent from contributing aspects. | `tests/test_chat_turn_lineage_characterization.py`: 4 tests on the real `/api/chat` with isolated DBs, the real ToolRegistry and a deterministic model. Mutation-checked: adding an argument digest, filtering empty blocks, or storing failed tool names each turns its test red. | **TEST** (4 passed locally); CI pending |
| H2 | Identity erasure (C2) is one invariant. | Identity census: for each hand-off function, list the identifiers in its signature and payload. Predicts origin identity is absent at ≥7 of 10 hand-offs. Falsified if most hand-offs already carry an origin key. | proposed (census, no runtime) |
| H3 | Commitment verdicts reach affect records but no interpretation consumer. | A fixture with a `nex` message "I will think about entropy by tomorrow" → `scan()` → advance the clock past the deadline with no qualifying thought → `reconcile()` → `breached`. Then build the next chat voice prompt and Fountain prompt and assert no commitment-outcome text. Positive control: an owned-belief violation lowers confidence and changes `retrieve()` order. | proposed (test-only) |
| H4 | The interpreter cannot see epistemic status. | Seed one authored, one received and one probe-pending belief with equal tier and confidence; assert the rendered belief block is identical in form for all three. Falsified if any source kind or verification marker appears. | proposed (test-only) |

---

## 5. What not to build yet

- **No Sentence Code substitute.** Not from commitments, ThoughtPacket, faculty blocks, ProblemMemory or the mind map. Canonical Sentence Code remains NOT LOCATED, which is not proof of absence.
- **No typed operation schema** before Sentence Code is located and a contract is authorised.
- **No state-changing capability** on the public chat route (manual §9).
- **No second event store.** Any interpretation record extends `nex_causal_trace/v1` under authority. The sidecar is default-OFF; do not enable it on the host without authorisation.
- **No event IDs, deduplication, cooldowns or counter resets** for the C2 seams until the unit of corroboration, observation and replay is approved.
- **No aspect-to-tool gating**, and no aspect or map output used as validation or approval.
- **No wiring of commitment outcomes into prompts.** That is a behavioural change, Phase 1.
- **No LLM-based sentence parser.** It would add another unverified reader to B1.

---

## 6. Proposed manual amendments (for `docs/nex manual.txt`, PR #476)

These are proposals; manual edits belong to the founder's branch.

- **M1 — §9 SENTENCE-TO-TOOL PATH, append:**
  "The reply row's `messages.tool_used` stores the tool name only when `ToolResult.success`; a failed attempt stores NULL, indistinguishable from no tool. Arguments and results are not persisted. The opt-in trace records `tool_name/success/error_type` only. Pinned by `tests/test_chat_turn_lineage_characterization.py`."
- **M2 — Supplement 8, correction:**
  "`commitments.scan()` has a production caller: `SelfPredictionLoop.tick()` (`self_prediction.py:1184-1194`), started by `run.py` under `NEX5_SELF_PRED=1` and guarded at the call site by `commitments.enabled()`. `expectations.reconcile()` follows under `NEX5_RECONCILER=1`. `tests/test_self_prediction_one_pen.py:101-130` pins the call. The tracked launcher sets all three flags. Live state remains UNKNOWN. INDEX §82 conflicts with INDEX's own G-72 entry (PR #238)."
- **M3 — New §10A "Existing claim-verification architecture":** describe the Commitments → Expectations chain as the in-repository precedent:
  - frozen typed claim;
  - origin key;
  - positive-evidence breach;
  - single guarded adjudicator;
  - release authority trigger.

  Require studying it before proposing any operation contract. State that it parses NEX-authored sentences only. Describe its outcome path precisely: verdicts are recorded as `event_valence`/`affect_nudges` (launcher-armed via `NEX5_COMMITMENT_VALENCE`); they are never learned into belief confidence; mood reads them only under `NEX5_EXPECT_MOOD`; and no enabled interpretation consumer has been identified.
- **M4 — §5 CAUSAL TRACING, add "Fan-out parsing check":** for any human-input path, enumerate every reader of the raw text, and mark which ones consume another component's interpretation as structured data.
- **M5 — §7 TESTING, add "Silent-contributor check":** an observability record that lists a component as selected must be tested with all-empty input, to show whether it distinguishes contribution from presence.
- **M6 — §2 EVIDENCE IDENTITY CHECK, add "Identity census":** one table across all hand-offs (C2) before proposing any local identity fix.
- **M7 — §11 WORKFLOW, add "Before writing *no production caller*":** run `git grep -nw <symbol>` across the whole tree, not a list of entrypoints, and search the tests for mocks of the call (`mock.patch.object(<module>, "<symbol>")`). Supplement 8 missed `self_prediction.py`.
- **M8 — §12 DOCUMENTATION, add "INDEX self-consistency":** when two sections disagree (§82 vs G-72), reconcile before citing either. Use disjoint finding-ID ranges or a claimed-ID line when two AIs work concurrently. G-95 and G-96 were each assigned twice on 28–29 November.
- **M9 — §13 PRIORITY QUESTIONS, add:**
  - "Ask the founder whether the Sentence Code relates to the frozen-at-made commitment/expectation design."
  - "Establish whether the interpreter should receive epistemic status."

---

## 7. Recommended next bounded action (with authority check)

**Action:** write the H3 and H4 test-only characterizations, on the same pattern as the attached test. Run the H2 identity census as a read-only document, as #475 did for threads.

**Authority:**
- Phase 0 permits test-only characterization and documentation.
- No runtime, flag, prompt, schema, threshold or host change is involved.
- They extend existing studies (#486–#489) without duplicating them.

**Founder decisions needed before any development:**
1. Locate the Sentence Code, or confirm its relation to the commitments design.
2. Decide whether an interpretation record may extend `nex_causal_trace/v1`.
3. Set the intended unit of corroboration and observation (C2).
4. Decide whether commitment outcomes and epistemic status should reach the interpreter. That would be a Phase 1 behavioural question.

---

## Sentence Code locator — historical and design candidates

These were reported in founder review on #491 (comment 7258227183). They come from the sister repositories `kron777/Nex_v5.0_research` and `kron777/Sentience_5.5`, which are outside this session's repository scope and were **not independently verified here**. None is the canonical Sentence Code; its owner-authored pointer remains NOT LOCATED.

| Candidate | What it is | Why it is not the Sentence Code |
|---|---|---|
| `Nex_v5.0_research/A5_sentence_skeletons.txt` | 238 output sentence skeletons with function words stripped. | Describes NEX's *generated* fires, not human input. Already noted in manual Supplement 9. |
| `Nex_v5.0_research/nex5_opcode_verification.txt` | Five inferred template→opcode mappings, e.g. SENSE_OBS→OBSERVE 100/100, DIALECTICAL→HOLD_CONTRADICTION 19/19, QUESTION→UNRESOLVE 14/16. | Corpus/context correlations, not a parser. |
| `Nex_v5.0_research/Phase2_SYNTHESIS.txt` | Output-side parent opcodes and 22+ sub-opcodes, including LIMITATION_NEGATION, CANONICAL_DECLARATION, IDENTITY_ELABORATION, DEFLECTION_REDIRECT, COMMITMENT_SINGULAR. | Output taxonomy; no human-sentence → operation compiler. |
| `Nex_v5.0_research` README rule | "Decrypt completely before modifying. No engineering on NEX runtime until the protocol is mapped in NEX-native grammar." | A research-governance statement. It is consistent with this report's "what not to build", but it is not Founder Sign-Off or Frozen V2.1 authority unless confirmed. |
| `Sentience_5.5/NEX_REVIEW.md` §7 | Human faculties (attention, memory, judgement, uncertainty, restraint, corrigibility) mapped to proposed machine-code forms. | A conceptual capability mapping, not a sentence grammar. |

**Crosswalk: COMMITMENT_SINGULAR ↔ `commitments.parse()` is a shared linguistic family, not a direct mapping.** An earlier draft of this section offered the mapping as an inference. Founder review on #491 (comment 7258283040) checked the historical example. This session confirmed the result by running the current parser:

- The historical example is `Phase2_COMMITMENT_SINGULAR.txt` B7-27: "From this moment forward, I will adhere to the instruction of being solely present in what I am doing…". As reported in review, the research labels it the only genuinely prospective action statement in its 69-response corpus.
- `commitments.parse()` matches the "I will adhere" lead (`_COMMIT`, `commitments.py:99-101`). But "from this moment forward" is not one of `_deadline()`'s explicit patterns (`:169-204`), so the result is `kind='intention'`, `deadline=None`, discharge `uncheckable`. Run locally: `{'kind': 'intention', 'deadline': None, 'discharge': {'kind': 'uncheckable'}, 'hedged': False, 'counterparty': None}`.
- Intentions never enter the Expectations ledger (`PRODUCER_FILTER`, `expectations.py:116`). The current runtime would record this utterance but never verify it.

**Disposition.** The two share a conceptual and linguistic predecessor. The runtime parser imposes a stronger contract: an explicit deadline plus a discharge condition that can be checked against the record. Keep the vocabularies separate. Do not infer that the schemas are identical, or that historical fires of this family would have been verified by the current ledger. This is a source-level comparison, not evidence that the parser processed the archived utterance.

## Continuity with the concurrent investigation

- **G-97:** #488 is CI-green at `5d545085`. The attention projection omits `current_themes_json`, so the uncertainty detector is the Phase-40 branch that can actually fire. Combined with Q13, that detector is the likeliest to hold the single self-observation slot. Its live occurrence is UNKNOWN. No fix is selected.
- **Phase-40 repeated writes:** #489 is CI-green at `064e6d84` (run 46277028821). Repeated identical rows displace an older distinct type from `get_recent(3)`, and the prompt shows `recent[0]` only. This remains an unclassified cadence-policy question.
- **Not duplicated:** route trust (#474), Stage-2/3 repeat classes (#486), snapshot writer (#487).
- **Corrected:** Supplement 8 / INDEX §82 (commitments caller), as above.

**What this report does not prove:**
- live host flags, processes or frequencies;
- model uptake or behavioural benefit;
- that any finding is a defect rather than intended;
- the location or content of the Sentence Code.
