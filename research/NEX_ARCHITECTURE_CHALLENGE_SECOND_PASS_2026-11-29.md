# NEX Architecture Challenge — second pass (#491 brief, comment 7258381727)

**SHAs:**
- `main`: `b0b1171dce7757daa20ce1f417de2530b789b6cc`.
- Report branch at the start of this pass: `ed97ff6dec5bcb03a2b04a4597d1f3afcb86c682`, CI green (run 46279867768).

**Scope:**
- Phase 0: source inspection, isolated test-only characterization and documentation.
- No runtime code, flag, prompt, schema, threshold, host state or action-authority change.
- The red-team was done inline rather than by a separate agent.

**Linked artefacts:**
- `research/NEX_IDENTITY_HANDOFF_CENSUS_2026-11-29.md`: workstream 2.
- `research/NEX_CHAT_FACULTY_SLOT_MATRIX_2026-11-29.md`: workstream 5.
- `tests/test_chat_belief_epistemic_render_characterization.py`: H4.
- `tests/test_commitment_outcome_consumers_characterization.py`: H3.
- `tests/test_surprise_signal_contract_characterization.py`: workstream 6.

---

## 1. What changed in our understanding

| Status | Item |
|---|---|
| **Confirmed (TEST)** | Path 1 feedback is end-to-end. A confirmed owned-belief expectation raises the basis belief's confidence, and the real chat route then renders that belief first with the raised badge (H3 positive control). |
| **Confirmed (TEST)** | Under the tracked launcher's flags, a breached commitment produces admitted negative `event_valence` and `affect_nudges` rows, but no mood change and no text in the next chat or Fountain prompt (H3). |
| **Confirmed (TEST)** | Belief `source` reaches the formatter boundary (the retriever SELECT carries it) and is dropped there. Authored, witnessed, received and probe beliefs at equal tier and confidence render identically (H4). |
| **New (TEST)** | Even with `NEX5_EXPECT_MOOD=1`, `mood_eligible()`'s both-signs gate blocks a one-sided commitment breach from moving mood (mutation M1b). |
| **New (TEST)** | One signal, two contracts. The crystallizer's `confidence_for_fire()` takes the latest `surprise_events` row in 60 s whatever its `surprise_flag`; AffectState counts only `surprise_flag = 1` rows. The real producer derives flags from score (>0.5 for `surprise_flag`, >0.8 for `big_surprise`), so the characterization now uses a producer-consistent moderate unflagged score of 0.3 (confidence rises but arousal does not) and a high flagged score of 0.9 (both rise). The earlier 0.9/unflagged fixture was impossible under the inspected `_verify()` path and has been corrected; this does not establish whether the different consumer eligibility rules are intended. |
| **New (SRC)** | A non-admin chat turn under the tracked launcher carries at most one faculty or support slot (`spectrum`), and that slot is `ORDER BY RANDOM()`. |
| **New (SRC)** | The "honest don't-know" gap gate decides from `belief_text.count("- [Tier")` (`gui/server.py:2048`). The decision is re-parsed from rendered prompt text. |
| **Corrected** | (a) reader count; (b) "only one structured hand-off"; (c) "tool outcomes never verified"; (d) two feedback paths; (e) commitment consumer. See §2. |
| **Corrected** | C2 "one invariant across ten seams". It is one invariant (E1–E3), one presentation family (E4–E6) and four unrelated contracts (census). |
| **Rejected** | The Phase-40 repeat writes (#489) as an *identity* case. They are an event-cadence question. |
| **Still unknown** | Live host flags and admin frequency; the intended units of corroboration and observation; whether the latest-row surprise coupling is intended; where the Sentence Code lives. |

## 2. Red-team of the first report (claims a–e)

| Claim | Strongest counter-evidence | Overstated? | Corrected wording | Anchors |
|---|---|---|---|---|
| (a) "about twenty readers" | With a membrane present, the fallback retriever and its tokenizer filter don't run. ToolCaller's three calls are one component. Six faculty stances, dialogue replay and provenance are admin-gated, and tag is flag-gated. | **Yes**, as an unconditional count | Up to 20 distinct components can read the raw sentence on the production path. About 10 run on a non-admin turn under the tracked launcher: membrane, ProblemMemory, SelfNarrative, ToolCaller, FocalSet retrieval, `_is_social`, the gap trigger (on gap only), `_is_instruction_query`, VoiceEngine (only in `use_substrate` voice mode, the AppState default) and `_strip_question_parrot`, plus the LLM. | `gui/server.py:1558, 1744, 1849, 1915-1918, 1988, 2049, 2092, 2193, 2210, 2634`; gates `:372, 527, 2349-2470` |
| (b) "only one structured hand-off" | Point-to-point structured values that are consumed downstream:<br>• `route_result` side, `register_hint`, `self_model_snap` (`:1583-1584, 1645-1648, 1668`);<br>• FocalSet candidates → WorkingMemory (`:1988-2000`);<br>• the ProblemMemory match id (`:1744-1746`);<br>• `ToolResult` → wrapper and `tool_used` (`:1918-1937, 2740`);<br>• `_is_social_q` → gap gate (`:2049-2053`);<br>• `belief_count` parsed from rendered text (`:2048`);<br>• `_is_instruction_query` → VoiceEngine gate (`:2193`). | **Yes. Rejected as worded** | NEX has no shared interpretation object. About nine point-to-point structured intermediates exist; none reaches ToolCaller. One decision, the gap gate, re-parses its input from rendered prompt text. | as listed |
| (c) "tool outcomes are never verified" | Pre-execution validation exists: regex selection; arithmetic character allowlist plus an AST node cap (`tool_caller.py:41-60`); a URL/CoinGecko target requirement; result bounding (`tools.py:69-75`); `ToolResult.success`. The current tools are read-only, so there is no external effect to verify. | **Partly** | Tools have pre-execution validation and result bounding. There is no post-execution independent check, no attribution of the source in the prompt (E4), no durable result or failure record (E5), and no reconciliation. | as listed; TEST `test_chat_turn_lineage_characterization.py` |
| (d) two belief-feedback paths | Path 2's surprise is a verified prediction error, but it weights whatever belief crystallizes next, not the claim that was predicted. It is a 60-second temporal-coincidence coupling. | **Partly** | Only path 1 feeds a verified outcome back into the claim it verifies (TEST). Path 2 couples the most recent prediction error to the next new belief's confidence, regardless of topic or flag (TEST). | `expectations.py:583-660`; `surprise_weighting.py:49-55`; `crystallizer.py:485-494` |
| (e) commitment outcomes have no enabled interpretation consumer | A consumer route exists in source: `mood_nudge` → AffectState valence → `affect_state.format_for_prompt()` → chat "Affective state: … (valence v)" (`gui/server.py:1861-1865`; `affect_state.py:236-247, 510-519`). | **No** under the launcher; **yes** if read as "no route exists" | No enabled consumer under the tracked launcher (TEST). One route to the chat prompt exists, gated by `NEX5_EXPECT_MOOD` and by the both-signs valence history. | as listed; TEST H3 |

## 3. Tests added in this pass

All pass locally. All run on isolated temporary databases through real production adapters, with a deterministic model and no network.

| File | Tests | What it crosses | Mutation checks (each red as intended) |
|---|---|---|---|
| `test_chat_belief_epistemic_render_characterization.py` | 3 | real `/api/chat` → real `MembraneState` (classifier, router, SelfModel) → real `BeliefRetriever` → real formatter | formatter renders `source`; retriever SELECT drops `source`; formatter flattens tier and confidence |
| `test_commitment_outcome_consumers_characterization.py` | 2 | real `commitments.scan` → `expectations.reconcile` → `AffectState._background_tick` → real chat route and real `FountainGenerator._build_prompt`; positive control `owned_belief` → `reconcile` → `_learn` → chat ordering | both mood gates opened; learning skips owned beliefs; affect consumer surfaces the commitment; Fountain prompt surfaces it. **M1b** (only the flag opened) stays green, showing the both-signs gate. |
| `test_surprise_signal_contract_characterization.py` | 2 | real `confidence_for_fire` and real `AffectState._background_tick` on one `surprise_events` table | crystallizer filters `surprise_flag`; AffectState drops its flag filter |

**One stand-in:** `types.SimpleNamespace(retriever=BeliefRetriever(...), get_disturbance=...)` occupies `AppState.world_model`. Only the real retriever is reached through it.

## 4. Sentence Code recovery (workstream 4): provenance and search spaces

| Space | Result |
|---|---|
| `kron777/Nex_v5.0`: 533 branches, 6,710 commits, 0 tags | The name, in any spelling (`sentence[ _-]?code`, `SentenceCode`), first appears on **28 Nov 2026** (`5e8fd21c`) in investigation documents. No earlier commit message, file content or deleted path contains it.<br>A history-wide `*.py` symbol search for sentence/intent/opcode encoders found only `classify_opcode()` (auto-probe, `1d2d0f2a`, 27 Apr 2026: an output-opcode classifier, ruled out in `d7bc714e`) and this PR's test.<br>`archive/` holds one file with no match. **Exhausted** for name and symbol. |
| `kron777/nex-development-relay` (private) | 5 files and 5 commits (25 Nov 2026): a relay protocol and one smoke test. **Exhausted**, no match. |
| `kron777/Lex_v1.0` | **Inaccessible** in this session: attaching it was refused by the session's permission classifier. |
| `Nex_v5.0_research`, `Sentience_5.5`, `Cent_v1.3`, `ReF-v1.1.1`, `Nexarion_v1.0`, `Nex_v4.0` | Searched by the concurrent investigation (#491 review comments; INDEX §83–84). Not re-searched here. |
| `Nex_v1.0`, `Mogger_v1.0`, `Revolver-v1.0`, `Dr_Octogon_v1.0`, `PaZoid`, `Poly_Tex`, `Mirror_Max-v1.0`, `Waller-v2.0`, `Pastey_v1.0`, `Theme_Switcher`, `Freqqi-Gator`, `nex-landing`, `shieldproject` | Accessible but **not searched** in this pass. |
| Development ZIP/archive; the owner's private documents | **Inaccessible**: no repository path to them is known. |

**Provenance classes:**
- **Owner-authored artefact:** NOT LOCATED.
- **Implementations of neighbouring ideas:** `commitments.parse` (NEX-output "I will … by T"), `auto_probe.classify_opcode` (output opcodes), `ToolCaller` (human-input capability selection).
- **Ports/crosswalks:** the `Nex_v5.0_research` opcode documents.
- **AI-generated derivatives:** the 28–29 November INDEX and research entries, including this report.

**The single missing owner pointer:** the repository and path, or archive name, of the Sentence Code as you authored it, ideally with one example sentence and its code.

## 5. Next three high-leverage unknowns (workstream 6), ranked

| Rank | Unknown | Why it ranks here | Falsifiable negative control | Phase |
|---|---|---|---|---|
| 1 | **Surprise coupling is temporal, not topical.** Every new Fountain belief's confidence is set from the latest prediction error in the last 60 s, whatever its topic or flag. | Launcher-armed and on by default. It touches every crystallized belief and feeds retrieval directly. Two consumers of the same table disagree on eligibility. Cheap to test. | Insert a surprise row about topic X; crystallize an unrelated thought about Y through the real crystallizer. If the stored confidence is boosted, the coupling is topic-blind. | Phase 0 test. Any filter or contract change waits for Gate 0. |
| 2 | **The gap gate counts `"- [Tier"` in rendered text.** | A behaviour gate (the LLM-bypass "honest don't-know") depends on formatter string shape and on whatever else is appended to `belief_text`. It overlaps #459 (tool result vs gap gate) but not on the string-parsing question. | Append a non-belief block that contains `- [Tier` (for example a ProblemMemory observation) under a thin retrieval. If the gate's count rises, the decision is driven by text shape. | Phase 0 test |
| 3 | **Tool failure and result are invisible to the durable record (E5); the web source is unattributed (E4).** | The boundary any future operation contract must cross; partly characterized (#474, this PR). | Two distinct allowed `web_fetch` URLs return the same body. Compare the raw user-message rows, the model-facing tool-result block, and the durable tool events separately. The raw user rows retain their different URLs; the tool-result block and `tool_execution` / `tool_prompt_injected` metadata are identical and contain no source URL. This proves there is no explicit source-to-result binding, not that the original URL is completely erased. | Phase 0 test; any contract waits for Gate 0 |

**Single best next bounded action:** the rank-1 test, a real crystallizer with an unrelated-topic surprise row, temporary DBs and a mutation check. It is test-only, deterministic and Phase 0. The authority check passes: no runtime change, and it extends this PR's surprise characterization.

## 6. Manual amendment destinations

These are proposals. Do not edit the actively edited manual branch until its owner reconciles them. Each row lists INDEX.md, `docs/nex manual.txt`, and the plain-text Claude handoff mirror (same section numbers as INDEX).

| Amendment | INDEX.md | `docs/nex manual.txt` | Mirror |
|---|---|---|---|
| **Commitments caller correction.** `SelfPredictionLoop.tick()` calls `commitments.scan()` under `commitments.enabled()`. The tracked launcher arms `NEX5_SELF_PRED`, `NEX5_COMMITMENTS`, `NEX5_RECONCILER`, `NEX5_COMMITMENT_VALENCE` and `NEX5_EXPECT_LEARN`. Live activation is UNKNOWN. | §82 (and reconcile with the G-72 entry) | Supplement 8 | §82 |
| Commitment outcome path, including the conditional mood route and the both-signs gate | §82 + new subsection | new §10A (report M3) | same |
| Tool provenance: failure invisible on the durable row, arguments re-derivable | §77 | Supplement 3 | §77 |
| Faculty slots: admin and flag gating (non-admin launcher turn carries only `spectrum`), `spectrum` randomness, `NEX_TAG_FEEDBACK_ON` namespace | §80 | Supplement 6 | §80 |
| C2 census split (one invariant, one presentation family, four unrelated contracts) | §110 | Supplement 36 | §110 |
| Phase-40 repeats are a cadence question, not an identity case | §124 | Supplement 49 | §124 |
| Surprise signal dual contract | new section after §124 | new supplement | same |
| Method: test the real adapter; mutation-check any first-run pass; check time windows before trusting a "not applied" assertion (the H3 first draft failed this) | §121 lesson block | §7 TESTING | same |

## 7. Status

**This pass added:**
- the five files above;
- no runtime code changes.

**Evidence:**
- local test runs as in §3;
- exact-head CI for this pass is pending.

**Blocked:**
- the Sentence Code owner pointer;
- `Lex_v1.0` access;
- live host observation, which Phase 0 doesn't authorise.


## 6. Follow-up execution record — ranked Phase 0 probes (29 November 2026)

All three high-leverage unknowns from §5 now have exact-head test evidence. They remain characterization only; no runtime contract has been changed.

| Rank | Probe | Exact head / workflow | Result | Interpretation |
|---|---|---|---|---|
| 1 | Surprise → belief coupling through the real producer and consumer (PR #494) | `efb20378d7f40ac95899f6761e3e6160b6df2c71` / `46296302237` | 3,084 passed, 7 skipped, 5 xfailed, 86 subtests | The fifth test calls real `PredictiveSubstrate._verify()` on controlled prediction/sense fixtures, persists the producer-written event, then passes that same event to the real `FountainCrystallizer`. Topic-blind weighting is confirmed; intended policy remains UNKNOWN. |
| 2 | Gap gate counts a ProblemMemory tier marker (PR #497) | `7170f3c864d2b08b1f2be5c49b7887cbbf2d3f55` / `46297574738` | 3,082 passed, 7 skipped, 5 xfailed, 86 subtests | With exactly one actual retrieved belief, a non-belief observation beginning `[Tier 6 | 0.99]` is formatted as `- [Tier ...]` and satisfies the literal text count. The intended unit (belief rows vs evidence blocks) remains a design decision. |
| 3 | Two web sources with identical body (this PR's `test_distinct_web_sources_with_same_body_have_no_tool_result_source_link`) | `7143aa69aea7237771dbe37dc8f04196bef1499a` / `46298845968` | 3,091 passed, 7 skipped, 5 xfailed, 86 subtests | Raw user rows retain the distinct URLs. The tool-result block and durable execution/injection metadata do not bind the URL to the result. The original sentence is preserved separately; explicit source-result provenance is missing. |

All three workflows passed the disposable sandbox and full baseline. The mind-map validator reports 30 nodes, 0 unverified, 12 dark and 2 blocked on the latest PR #491 run; existing warnings remain. The source identity test mocks only the HTTP opener and uses the real chat route, ToolCaller and ToolRegistry. No runtime, prompt, trace schema, allowlist, threshold, host state or action-authority change was made.

### Decisions still reserved

1. Is the 60-second latest-row surprise weighting intentionally topic/type/flag-blind?
2. Should `CHAT_GAP_MIN_BELIEFS` count belief records or all rendered evidence blocks?
3. Should a future tool-result contract persist a source/argument digest and bind it to a result digest, with explicit untrusted-content classification?

These are policy/design decisions, not automatic fixes. Phase 0/Gate 0 remains in force.

### Sentence Code remains the hard integration blocker

The canonical owner-authored Sentence Code remains NOT LOCATED across the bounded NEX/Sentience/research sources. Do not reconstruct it. The missing owner pointer remains the repository/path or archive name, ideally with one example human sentence and its corresponding code. The Sentence-to-machine progress bar remains 20% (1/5); the three supporting probes do not complete the canonical artifact, typed-operation, approval/execution/verification or end-to-end milestones.


### Rank-3 provenance precision correction — 29 November 2026

A deeper read of `influence_trace.py` and the chat route corrected the earlier shorthand “no source-to-result link”. The input-level graph does contain an explicit relationship:

- `input_arrival` stores a SHA-256 digest and length for the full prompt.
- The user-message `sqlite_writer_delta` event has `input_arrival` as parent and stores the database row ID.
- `tool_execution` also has `input_arrival` as parent.
- `tool_prompt_injected` has `tool_execution` as parent.

The remaining gap is narrower and more important: the graph does not separately record/bind the exact extracted URL argument to the fetched result, nor does it record argument/result digests. If a prompt contains multiple candidate sources, the current event metadata cannot identify which exact argument produced which body. The test now asserts both the existing input-level lineage and the missing argument/result binding, so it protects the distinction against future overstatement.

No runtime or trace-schema change; test/report only.
