# Identity hand-off census: the ten C2 seams (#491, workstream 2)

**Snapshot:** source at `main` `b0b1171dce7757daa20ce1f417de2530b789b6cc`; report branch head `ed97ff6d` when this pass began.

**Scope:** Phase 0 source inspection only. No IDs, deduplication, schema or runtime change.

**Question:** the first report (§2 C2) grouped ten seams under one invariant: identity is dropped at a hand-off, and downstream counters then treat updates as cases. This pass checks each edge separately:
- producer payload;
- adapter;
- consumer;
- persistence;
- terminal effect.

It then asks whether one invariant really explains them.

**Classes:**
- **ESSENTIAL:** a stated or evident requirement needs the identity.
- **INTENTIONAL:** dropped by design or as the side effect of a designed mechanism.
- **RECOVERABLE:** obtainable later by a stable join or deterministic re-derivation.
- **UNKNOWN:** depends on a contract that has not been located.

Only losses evidenced in source or tests are counted.

| # | Edge | Producer → adapter → consumer | Identity not carried | Persisted? | Terminal effect | Class | Evidence |
|---|---|---|---|---|---|---|---|
| E1 | sense row → post-F hook | `run_pipeline` → `hook({sensation_source, branch_id, magnitude, valence})` (`pipeline.py:139-148`) → `PipelineHooks` | `sense_events.id`, payload, timestamp | No. `pipeline_events` has no sense-id column (`dynamic.sql:22-31`) | corroboration and promotion | UNKNOWN (unit of corroboration not located) | SRC; CI #486 |
| E2 | hook / consolidator → promoter | `corroborate(belief_id)` (`promotion.py:118`) | calling pathway, source row, branch, pass | No. `promotion_log` holds 4 generic fields | `corroboration_count`, tier | UNKNOWN (same contract) | SRC; CI #486 |
| E3 | feed poll → sense_events | `parse_rss` payload `{title, link, summary, published, authors, tags}` (`feeds/_helpers.py:31-40`) | provider GUID | Partly: `link` stays in the payload | duplicate rows (Supp 35) | RECOVERABLE (stable join on payload `link` where present) | SRC; CI #486 |
| E4 | `web_fetch` result → prompt wrapper | `ToolResult.input` holds the URL → `build_tool_prompt()` (`tool_caller.py:106-112`) | source URL | No. `ToolResult` is never stored | model-facing text | ESSENTIAL per the manual's own requirement (Supp 3, non-governing) | SRC; CI #474 (XFAIL) |
| E5 | chat tool execution → durable store | `ToolRegistry.execute` → `messages.tool_used` (name only, on success; `gui/server.py:2740-2746`) | arguments, result, failure | Name only | reply text | Arguments RECOVERABLE (re-derive from `messages.content`). Results recoverable only for the deterministic `python_exec`. Failure is lost (NULL ≡ no tool) unless the trace is ON | SRC; TEST `test_chat_turn_lineage_characterization.py` |
| E6 | faculty assembly → trace | `_assemble_chat_blocks` → `trace.selection(selected_order=…)` (`gui/server.py:241-270`) | which kinds carried text | No (kinds only; no per-block length) | observability only | UNKNOWN (trace contract intent) | TEST (same file) |
| E7 | Phase-40 detector → meta_cognition_events | `_detect_drift` → `_write_event` INSERT | the condition already reported | Rows are identical apart from `created_at` | `recent[0]` prompt slot | **Not an identity loss.** An event-cadence policy question, mis-grouped in the first report | CI #489 |
| E8 | resumption → `beliefs.created_at` | `_promote_beliefs` UPDATE `created_at = now-1` (`resumption.py:132-150`) | original birth time | No (overwritten) | recency, drive, dormancy, decay (Supp 18) | INTENTIONAL (designed promotion; the birth-time loss is a side effect) | SRC |
| E9 | interoception → SelfModel | `_last_payload` (`self_model.py:26-35`) → `interoception{…}` (`:101-106`) | sample timestamp, `last_created_at`, delta | Yes (`sense_events` row keeps them) | INSIDE prompt line | RECOVERABLE (same row) | SRC |
| E10 | SelfMindView history → attention detector | `aspect_history("attention")` column list omits the stored `current_themes_json` (`self_mind_view.py:418` stored; projection `:531-560`) | a stored field | Yes (column exists) | detector cannot fire (G-97) | RECOVERABLE. A projection/consumer contract mismatch, not identity | SRC; CI #488 |

## Result

**Evidenced losses that are not recoverable:**
- E1, E2;
- E5's failure flag and its non-deterministic results;
- E6;
- E8.

**Recoverable by stable join or re-derivation:** E3, E5's arguments, E9, E10.

**Not an identity case:** E7.

**One invariant? No.** The first report overstated C2. The ten seams fall into three groups:

1. **Evidence accumulated without case identity (E1, E2; E3 feeds it).** Several pathways and repeat classes update one scalar counter that keeps no origin. This is a genuine shared invariant, already the subject of Supplements 31–36. The intended unit of corroboration remains UNKNOWN.
2. **Provenance dropped at the presentation or observability boundary (E4, E5, E6).** The information exists in process: the `ToolResult` URL, the arguments, the block texts. It is not carried to the prompt, the durable reply row or the trace. Each drop is a separate design choice, not one mechanism.
3. **Unrelated local contracts (E7, E8, E9, E10):** event cadence, a designed timestamp overwrite, a presentation choice, and a projection omission.

**Corrected C2 wording.** Origin identity is not carried into the shared corroboration counter (E1–E3). Separately, provenance is dropped where tool and faculty information is presented (E4–E6). Four further seams are distinct local contracts.

**What this does not establish:** the intended corroboration unit, any trace or presentation contract, whether any loss is a defect, or live frequency.
