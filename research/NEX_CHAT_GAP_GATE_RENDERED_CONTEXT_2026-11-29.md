# Chat graph-gap gate and rendered context — Phase 0 characterization

**Source snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Question:** does the chat "honest don't-know" gate count actual retrieved beliefs, or does it count formatting markers in the assembled prompt-context string?  
**Scope:** one isolated route-level test and source note. No runtime, policy, flag, schema, prompt or host change.

## Source trace

1. `gui.server.api_chat()` starts `belief_text` from the Membrane's `route_result["belief_text"]` or the fallback `format_beliefs_for_prompt(beliefs)`.
2. It then appends multiple non-belief/context blocks to the same string, including BehaviouralSelfModel, Harmonizer, disturbance tension, ProblemMemory, Metacognition, NovelAssociation, SelfNarrative, AffectState, DriveEmergence, SelfMindView, SocialPresence and successful ToolCaller output.
3. Tool output reaches this string through `ToolCaller.build_tool_prompt()`, which wraps the `ToolResult.output` in a "Tool used / Result" block. `ToolRegistry._web_fetch()` extracts up to 2,000 characters from an allowlisted HTTP response and collapses whitespace; it does not remove the literal `- [Tier` substring.
4. Only after these appends, the gate computes `belief_count = belief_text.count("- [Tier")` and compares it with `CHAT_GAP_MIN_BELIEFS = 2`. Probe/social/Philosophical exceptions are separate.
5. Thus the value called `belief_count` is a count of substrings in the entire assembled text, not a count returned from the belief retriever or a typed collection.

## Characterization

`tests/test_chat_gap_gate_rendered_context_characterization.py` runs the real Flask `POST /api/chat` route with:
- an empty temporary beliefs store and the real `BeliefRetriever`;
- the real `ToolCaller` and `ToolRegistry`, selecting the explicit Reuters URL and invoking `web_fetch`;
- a mocked HTTP response only, and a deterministic `VoiceClient` callback instead of a live model;
- explicit `Technical` register so the Philosophical thin-graph exception does not apply.

Two runs differ only in fetched body text:
- **Ordinary body:** no `- [Tier` substring. There are zero retrieved beliefs; the successful external fetch still reaches the route, but the gap gate returns "That doesn't reach my graph right now." and does not call the model.
- **Marker body:** contains two ordinary occurrences of `- [Tier`. The beliefs store is still empty and the real retriever still returns no beliefs, but `belief_count` reaches 2 and the deterministic model is called.

The controlled external text is not inserted into the beliefs database. The test therefore distinguishes graph evidence from context text at the exact production decision boundary.

## Disposition

**Source-confirmed + test characterization; intended policy UNKNOWN.** The current implementation demonstrably lets a non-belief tool-result string satisfy a gate whose variable and constant describe belief count. Whether successful external retrieval should independently permit a reply is a policy question. The more specific mismatch is that the current decision cannot tell the difference between:
- two retrieved belief records formatted with the marker; and
- arbitrary appended context containing the same marker text.

Do not change the threshold, formatter, tool contract, prompt or gate in Phase 0. First establish whether the gate is intended to count graph beliefs only, or all grounded evidence available to the reply. If that contract is "graph beliefs only", a future authorized design should use the actual structured retrieval count rather than reparsing the presentation string; that is a candidate, not a selected fix.

## Method finding for the development manual

Add a **rendered-string control-boundary check** to the projection-boundary audit:

- When a gate uses formatted text to infer a count, status or eligibility, identify every producer that can append to that text before the gate.
- Compare the intended semantic unit (for example, belief records) with the actual parsed unit (for example, occurrences of a display prefix).
- Use a paired route-level test with a negative control: hold the underlying structured data constant and vary only a matching substring in a non-target block.
- Assert the next observable consequence (here, whether the actual model client is reached), not only the intermediate count.
- Do not conclude that every non-belief block is invalid evidence; establish which evidence classes the gate is meant to accept.

This complements the other current projection lessons: preserve identity across producer→adapter→consumer boundaries, and never assume that a successful unit test of a consumer proves the real projection delivered its required fields.

**Validation:** test committed to a Phase 0 branch; exact-head CI pending. No runtime change, no Gate 0 progression, no host observation and no cognitive/action policy change.
