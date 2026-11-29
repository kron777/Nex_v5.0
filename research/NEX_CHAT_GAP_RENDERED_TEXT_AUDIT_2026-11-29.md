# Chat gap-gate dependence on rendered belief text — Phase 0

**Source snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Purpose:** test whether non-belief text appended to `belief_text` can satisfy the chat gap gate's marker count.  
**Scope:** isolated test and audit only. No runtime, prompt, flag, schema, threshold, host, database or authority changes.

## Source path

1. `api_chat` defaults to the `Philosophical` register when no override is supplied (`gui/server.py:1480-1488`).
2. The route calls the real membrane and belief retriever, then appends a matched `ProblemMemory.format_for_prompt()` block to `belief_text` (`gui/server.py:1744-1746`). ProblemMemory's block includes its title, description and observations (`theory_x/stage7_sustained/problem_memory.py:266-283`); each observation is prefixed with `- `.
3. The gap gate computes `belief_count = belief_text.count("- [Tier")` (`gui/server.py:2048`) and compares it with `CHAT_GAP_MIN_BELIEFS = 2` (`gui/server.py:650`).
4. The gate is conditional: probes, social queries and registers in `_ALLOW_THIN_REGISTERS` bypass it; that set includes `Philosophical` (`gui/server.py:655, 2050-2053`). Therefore the default register does not exercise the gap gate at all. The relevant affected path is an explicit non-allow-thin register such as `Conversational`.

## Characterization

`tests/test_chat_gap_rendered_text_count.py` crosses the real `/api/chat` route, `MembraneState`, `BeliefRetriever`, `ProblemMemory` adapter and prompt formatter using isolated temporary DBs and a deterministic model.

- **Negative control:** a matched open ProblemMemory record with plain observations, no beliefs and an explicit `Conversational` register does not call the model; the gap refusal returns.
- **Marker case:** the same setup has two ProblemMemory observations containing `- [Tier`. No beliefs exist, but the rendered text count reaches two and the model is called. Both injected observations are present in the model request.
- **Default-route control:** with no beliefs and no marker text, the default `Philosophical` register still calls the model because it is explicitly exempt from the gap gate.

This establishes that, on the gated register path, the count is a count of matching text fragments in the assembled block, not a count of rows returned by the belief retriever. It also limits the operational scope: the default chat register is exempt. The test does not establish live frequency, model uptake or behavioural harm.

## Contract questions, not selected fixes

- Is the gap gate intended to count rendered belief lines, or actual retrieved belief records?
- Should other prompt contributors be permitted to emit a string that matches the belief-line prefix?
- Is the `Philosophical` exemption intentional for every default chat turn?
- Should the formatter expose a typed count alongside text, or is string parsing an accepted contract?

Do not change the gate, register policy, formatter, or ProblemMemory output from this evidence alone. This is a Phase 0 characterization, not authorization to alter a behavioural gate. Phase 1/Gate 0 authority remains unchanged.

**Evidence classification:** source-confirmed route + isolated real-route test; exact-head CI pending. Host activation/frequency, model uptake, intended policy and behavioural effect remain UNKNOWN.
