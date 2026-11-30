# NEX ACTION/COMMITMENT_SINGULAR research versus current commitment ledger

Date: 30 November 2026
NEX source snapshot: main `b0b1171dce7757daa20ce1f417de2530b789b6cc`
Research source: `kron777/Nex_v5.0_research` main as inspected 30 November 2026
Status: Phase 0 semantic crosswalk; no runtime changes.

## Historical opcode observation

`Phase2_COMMITMENT_SINGULAR.txt` (research blob `7bba123ff034bccf4b8b471312be94c8fbc958f4`) reports only two examples in the 69-response chat sample and explicitly marks the sample insufficient for a robust structural verdict.

- B7-27: after the user says “when you are talking, only talk … only DO it!”, NEX replies “From this moment forward, I will adhere to the instruction of being solely present…”. The archive calls this the only genuine prospective behavioral commitment in the sample.
- B7-48: “what actions I take” is classed as enactive description, but it is a present-habitual subordinate phrase, not a forward commitment.

The archive classifies both as REACTIVE and user-input-grounded. It says no fountain predecessor/successor and no repeated commitment burst. This is a language-response observation, not a tool operation, parsed command or execution receipt. The corpus offers one actual prospective promise and one enactive description, with no evidence of arbitrary sentence-to-operation syntax.

## Current ledger contract

Current `theory_x/stage_world/commitments.py` (blob `779b928e6db9d95c46858853964953c8673b55b4`) has a clear and deliberately narrow contract:

- The module docstring says a commitment exists only when **she** states an intention in her own voice with an explicit time-bound discharge condition, such as “I will X by T”.
- `_COMMIT` recognises “I will” and several related first-person future/commitment prefixes. `_deadline()` extracts only explicit dates/times/durations from the statement.
- `parse()` sets `kind="commitment"` only when a deadline was extracted. Without one, the phrase is an `intention`; hedged statements also remain intentions.
- The only checkable discharge families are `think` (a qualifying Fountain thought in the deadline window) and `speak` (her reply in an operator/admin session). Other content is `uncheckable` and learning-only.
- The record carries statement, obligation, discharge definition, deadline, counterparty, and a frozen evidence/basis snapshot. It is an obligation/reconciliation ledger, not an executable operation schema.
- Its hard boundary says commitments never write to the belief graph, create an opposing edge, demote/pause a belief or change confidence.

The route-level scanner `scan()` confirms the speaker boundary: it reads Fountain thoughts and chat rows, but calls `parse()` only for `role == "nex"`. A user/admin message is not converted into a commitment; a narrow user path checks for an explicit counterparty-release phrase against an existing NEX commitment. This is consistent with the earlier INDEX §160 wiring census.

## Static comparison of B7-27 with the current parser

The archived B7-27 sentence begins with “I will”, so it matches the current prefix grammar. But it contains no explicit deadline. By the current source rule, a replay through `parse()` would be an `intention`, not a `commitment`. The historical corpus text is not replayed against a current database or runtime in this pass; this is a source-derived prediction, not a reproduced experiment.

Even if a future sentence creates a checkable commitment, the ledger only tracks a bounded thought/speech discharge condition. It does not produce a ToolCaller request, typed tool arguments, approval ticket, external operation or ToolResult. Thus the historical COMMITMENT_SINGULAR and the current ledger are adjacent semantic precedents, not the missing human-sentence-to-machine-operation compiler.

## Meaning for the Sentence Code search

This crosswalk supplies one possible linguistic pattern (“I will [future action]”) and one typed tracking structure, but it does not define:
- how to interpret an arbitrary imperative from a human;
- how to distinguish request, instruction, question, refusal, quotation or hypothetical;
- how to bind an action verb to a capability and typed arguments;
- how to validate preconditions or authority;
- how to record actual execution and verify the resulting effect.

Do not broaden the commitment parser to user utterances or turn the commitment ledger into a command router. Such changes would conflate obligation tracking with operation execution and require separate governance/semantics.

## Evidence and boundaries

Evidence: direct read of the historical sub-opcode artifact and current parser/scanner source; source-derived static comparison only. No runtime replay, test, host inspection, or behavioral experiment was performed. No code, prompt, schema, flag, threshold, approval authority, host state, frozen specification, roadmap or backlog status changed. Phase 0 / Gate 0 remains pending.
