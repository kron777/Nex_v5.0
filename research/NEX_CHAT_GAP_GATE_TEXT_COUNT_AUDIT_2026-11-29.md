# Chat gap-gate text-count boundary — Phase 0 characterization

**Source snapshot:** main `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Branch:** `phase0/chat-gap-gate-text-count-2026-11-29`  
**Scope:** test and research only. No runtime, prompt, flag, schema, threshold, live DB, host state or action-authority change.

## Source path

`gui/server.py` assembles `belief_text` from the Membrane/BeliefRetriever result, then appends other material before calculating:

```python
belief_count = belief_text.count("- [Tier") if belief_text else 0
```

The result is compared with `CHAT_GAP_MIN_BELIEFS = 2`. For a non-probe, non-social turn outside the Philosophical register, fewer than two matches causes the route to persist `CHAT_GAP_REFUSAL` and bypass the VoiceClient.

One real non-belief producer can feed that counter:

- `gui.server.py` calls `state.problem_memory.find_matching(prompt)`.
- When a match exists, it appends `state.problem_memory.format_for_prompt(matching[0]["id"])` to the same `belief_text`.
- `theory_x/stage2_dynamic/__init__.py` registers `focus_loop` as a Stage-2 worker and starts it with the other dynamic loops after the startup gate is released.
- `theory_x/sustained/focus_loop.py::focus_loop()` ticks every 60 seconds. Its `focus_tick()` selects one open problem, reads the latest `fountain_events.thought`, and when that thought is at least 300 characters and related to the selected focus title, appends it to `open_problems.observations` through `_append_observation()`.
- The thought text is stored as-is; it does not become a row in the `beliefs` table.
- `ProblemMemory.format_for_prompt()` formats each saved observation as `- {observation text}`.
- Therefore a long, focus-related Fountain thought containing a belief-shaped line can be preserved in ProblemMemory as an observation, not a row in the `beliefs` table.

Therefore a ProblemMemory observation beginning with `[Tier ...]` becomes a rendered line beginning `- [Tier ...]`, which the later substring count treats exactly like a retrieved belief. The source path is confirmed; whether this is an intended count of all evidence blocks or an unintended count of belief-shaped text is a contract question.

## Controlled test

`tests/test_chat_gap_gate_text_count_characterization.py` uses isolated temporary databases and:

- one real belief retrieved by the actual `BeliefRetriever`;
- a synthetic recent Fountain event in the temporary dynamic database;
- the real `focus_tick(state)` entry point, which performs production focus selection, latest-Fountain-thought read, 300-character/relatedness guards and observation writeback;
- the real `ProblemMemory` reader, matcher and formatter;
- the real `MembraneState` / `QueryRouter`;
- the Flask `POST /api/chat` route;
- a deterministic `VoiceClient` callback that captures any outgoing model request.

Three conditions distinguish the effect:

1. One belief, no matching ProblemMemory record → gap refusal, zero model calls.
2. One belief plus a benign observation → gap refusal, zero model calls.
3. One belief plus an observation formatted as `- [Tier 6 | 0.99] ...` → two marker occurrences, one actual belief row, model is called.

The test explicitly selects the Technical register so the default Philosophical thin-register exemption does not bypass the gate. The marker-bearing observation is fed through the full FocusLoop tick and passes the same production guards; it remains one ProblemMemory observation and does not create another belief. The prompt is neither probe nor social. No actual model/network request or live database is used.

## Disposition and limits

This characterizes a false-positive possibility in the **belief-count proxy**, not a claim that the existing threshold or overall refusal policy is wrong. It does not change the marker, parser, count semantics, threshold or prompt. The intended scope—actual belief rows only vs all belief-formatted evidence—remains UNKNOWN.

A possible next Phase 0 question, after this seam is validated: should the gap gate consume a structured count already available from retrieval, or is counting all explicitly formatted belief-like evidence intentional? Do not implement either option before the contract is reviewed.

**Evidence labels:** source-confirmed projection/writer path; deterministic fixture/test-verified route effect pending exact-head CI; live frequency and behavioural consequences UNKNOWN.


## Additional producer: external web_fetch result (29 November 2026)

A complementary test, `tests/test_chat_gap_gate_web_fetch_characterization.py`, exercises a second upstream producer that writes into the same assembled `belief_text`:

- `ToolCaller.should_use_tool()` selects `web_fetch` for the explicit Reuters URL in the human sentence.
- The real `ToolRegistry._web_fetch()` checks the allowlisted Reuters domain and consumes a controlled HTTP response.
- The returned `ToolResult.output` passes through the real `ToolCaller.build_tool_prompt()` and is appended to `belief_text` before the literal marker count.
- The real `BeliefRetriever` is asserted to return zero matches for a unique-token query; the standard initializer's seed beliefs are not mistaken for a zero-row database.
- In the paired negative control, ordinary fetched text leaves the route below the gate and the refusal is returned without calling the model. With exactly two `- [Tier` markers in the external body, the same empty-retrieval route calls the deterministic VoiceClient.

This is a distinct **producer path**, not a new underlying defect class: both the FocusLoop/ProblemMemory test above and the web_fetch test demonstrate that heterogeneous context sources feed one rendered-string counter. The combined finding is therefore a projection/control-boundary issue at the final `belief_text` assembly boundary, with multiple producer routes and potentially different policy status. The tests do not decide whether web evidence or ProblemMemory observations should be allowed to satisfy the gate; they show only that the current implementation treats any matching marker as a counted belief.

**Manual-method extension:** the projection-boundary checklist should enumerate *all writers to the shared rendered object* between its initial construction and the decision, not just the nearest preceding adapter. Use one negative control per distinct producer family where that family has a different trust/meaning contract. Then deduplicate the finding at the consumer boundary rather than opening unrelated defects for each writer.

**Follow-up status:** this test was added on the same Phase 0 branch as the FocusLoop/ProblemMemory test, so both producer paths can be reviewed and verified together. Exact-head CI for the combined branch is pending. No runtime code, thresholds, prompt, schema, flag, host or action-authority change.


## Register AUTO control — zero-retrieval route confirmation (29 November 2026)

A follow-up test, `tests/test_chat_auto_register_fallback_characterization.py`, joins the source-level UI path to the real route behaviour:

- The HTML dropdown's first option is `AUTO` with value `""`; `app.js` sends `register: reg || undefined`, so AUTO omits the register field.
- The route's no-register fallback selects Philosophical; `voice.registers.default_register()` and the current `classify()` stub both return Conversational, but neither is called by that API branch.
- The new test uses a unique-token query and explicitly asserts that the real `BeliefRetriever` returns no rows (the standard DB initializer seeds baseline beliefs).
- It sends `POST /api/chat` without a register, then asserts that the response register is Philosophical and the deterministic model request is made despite zero actual retrieval matches. This is the register's `_ALLOW_THIN_REGISTERS` exemption, not evidence that the gap counter saw belief rows.

**Fixture history:** the earlier PR #495 attempt failed its full run because its supposed no-belief/plain-text control used a generic query that matched seeded baseline beliefs. The test expected no model call but the route had a real belief hit. Do not use that failed run as evidence. The new fixture uses the same unique-token/retriever assertion discipline as the green #497 tests.

**Disposition:** the route consequence is now characterized with a valid zero-retrieval fixture. The AUTO label / fixed Philosophical fallback remains a UI/API contract ambiguity, not an automatic defect verdict: the server comment says the override was intentionally made for probe-quality richness. No label, register selection, classifier or gate change is selected. See manual Supplement 56, INDEX §132, and `research/NEX_CHAT_AUTO_REGISTER_FALLBACK_AUDIT_2026-11-29.md`.


### AUTO-test fixture correction — seeded lexical matches (29 November 2026)

The first exact-head run with the new AUTO route control, workflow `46301172232`, failed its precondition that the real BeliefRetriever returned zero rows. The query was `Tell me about quuxion zorbital fluminal?`; although three tokens were synthetic, the ordinary words `tell` and `about` matched seeded baseline beliefs, and the retriever returned six rows. This was not an API/register behaviour failure; the route precondition was false.

The fixture is corrected to `Quuxion zorbital fluminal?`, containing only the synthetic lexical tokens. The test still explicitly asserts the real retriever result is empty before the POST. This follows the earlier #495 and the first attempt on this test: the initializer seeds beliefs, so “we did not add any fixture beliefs” is not equivalent to zero retrieval. Corrected head exact CI is pending; no pass is claimed yet.


### AUTO-test route realism refinement — real Membrane (29 November 2026)

The corrected zero-retrieval test is now wired through the real `MembraneState`, `QueryRouter`, `SelfModel` and `BeliefRetriever`, rather than only the route's fallback-retriever path. The unique query `Quuxion zorbital fluminal?` is asserted OUTSIDE by the production classifier. The router's OUTSIDE result carries `register_hint=None`, so the API's initial Philosophical fallback remains unchanged. This follows the exact production chain more closely; the existing explicit no-register/default-helper assertions and deterministic VoiceClient capture remain. New test commit `cd39e9a0bd61200e5821becee18f316380583b77`; exact-head CI is pending.


## Exact-head validation — combined gap gate and AUTO route controls (29 November 2026)

Expanded PR #497 head `961f317201396716a491984605e1669f6aefaf36`, workflow `46302088104`, passed **3,084 passed, 7 skipped, 5 xfailed, 86 subtests passed**. The disposable sandbox probe and full baseline passed. The validated head includes the FocusLoop → ProblemMemory producer path, ToolCaller → web_fetch producer path, and the zero-retrieval AUTO route control through the real OUTSIDE Membrane/QueryRouter. The test validates controlled route behavior; live-host frequency and the intended AUTO policy remain UNKNOWN.
