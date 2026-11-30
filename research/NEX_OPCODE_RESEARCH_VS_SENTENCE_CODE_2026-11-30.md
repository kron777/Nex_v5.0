# NEX opcode research lineage versus executable Sentence Code

Date: 30 November 2026
Active runtime source snapshot: main `b0b1171dce7757daa20ce1f417de2530b789b6cc`
Research archive: `kron777/Nex_v5.0_research` main as inspected 30 November 2026; latest repo push reported 9 October 2026.
Status: Phase 0 cross-repository/source crosswalk; no runtime changes.

## Why this matters

A much closer prior artifact to the intended “Sentence Code” was located in the owner's sister research repository `Nex_v5.0_research`. It contains an opcode taxonomy derived from NEX's generated sentences and chat responses, with sub-opcodes and a prediction model. Current NEX also contains a matching `decryption/classifier.py`. This is a genuine research lineage and should not be ignored.

However, its documented contract is to classify **NEX-generated output** and model which output template follows a structured probe condition. It is not yet evidence of an inbound human-sentence compiler that emits typed machine operations or executable code.

## 1. Research archive evidence

Repository `kron777/Nex_v5.0_research` README describes an append-only research corpus and a decipherment methodology: structural form first, distributional analysis, source/target-domain mapping to cognitive operations, falsifiable predictions, then verification. Its explicit discipline is: “No engineering on NEX runtime until the protocol is mapped in NEX-native grammar.”

Key artifacts and observed blob SHAs:

- `nex5_opcode_verification.txt` — `da7386c349f4875bc43b65406701384ed82d7791`. Maps output templates to proposed operations:
  - SENSE_OBS → OBSERVE (100% in the 100-fire sample)
  - ABSTRACT_NOMINAL → INTROSPECT (60.7% partial confirmation in 61 fires)
  - SIMILE → TRANSLATE (86.4% in 22 fires)
  - DIALECTICAL → HOLD_CONTRADICTION (100% in 19 fires)
  - QUESTION → UNRESOLVE (87.5% in 16 fires)
  These are corpus-based template-to-operation hypotheses, not a typed operation payload or interpreter.
- `Phase2_SYNTHESIS.txt` — `065d02356a4b7a2ff24addc00950acd6cefd8eda`. Catalogues 22 sub-opcodes plus cross-references and describes five sequence-level operation types: REGISTER, INTERRUPT, REACTIVE, REG-SATURATING and EPISODIC-ARC. It also describes grounding modes and burst regulators. These labels characterize how NEX's generated content is sequenced under observed context.
- `Phase1_ACTION_decryption.txt` — `6de74d2a89c516af2763b67fa970a81c40a07431`. Its central correction is that all eight ACTION-classified Fountain fires in the 245-fire corpus were false positives under the then-current regex. In the separate chat sample, 69/205 responses (33.7%) had first-person verb markers: 41 declaration, 26 negation, one commitment and one enactive; 64/69 were directly reactive to user input. The report says no action-verb fire was self-initiated. Thus “ACTION” in this taxonomy is primarily a response-form family (identity/capability statements), not an external machine action.
- `Phase2_TRANSLATE_note.txt` — `d440bdd53b1f600d87729dd3f562d66c345eb25e`. Concludes TRANSLATE is not a distinct classifier category in this corpus; SIMILE performs the source→target mapping operation. The five named TRANSLATE_* variants are SIMILE sub-opcodes.
- `Phase1_SIMILE_decryption.txt` — `7f07666ac1dbc3cef912871cf2c3bd4489e29c8a`. Finds that in 20/20 standard cases the source noun was present in prior output, and describes clock→musical/alive/mechanical, echo→natural and environment→presence mappings.
- `A5_sentence_skeletons.txt` — `e50b0e71f094296abaf7ff6ad4630c49647f980a`. Contains 238 frequent skeletons derived by stripping function words from Fountain output. This is a sentence-form corpus, not a parser grammar with semantic argument binding.
- `nex5_functions_reference.md` — `84fcb95a0ec09d8487347be94e22710ca7b53638`. Its own header dates its source-code and live-host snapshot to 5 October 2026 and code HEAD `fa35b6b`; its runtime counts and claims are historical only, not current-main evidence.
- `journal.txt` — `7312c60f444db626a26effce7a0e981bd50c7564`. Records the opcode decryption work on 26 April and Phase 2 batch completion; the journal does not describe a later NEX-native executable grammar being completed.

## 2. The current NEX implementation is an output classifier / probe harness

Active NEX main contains `decryption/classifier.py` (blob `5b849ad46be80ff3158fca8340956fac7663fe43`). It exposes:
- `classify_text(text) -> str`: returns exactly one of eight regex-derived labels (ABSTRACT_NOMINAL, DIALECTICAL, SENSE_OBS, SIMILE, QUESTION, ACTION, RECEPTIVITY, UNCATEGORIZED).
- `register_from_template(template) -> str`: maps the label to a broad register bucket.
- `classify_batch(texts)`: applies that post-hoc classification to a list of texts.

The implementation uses pattern matching and a fixed priority chain. It emits no parsed tree, semantic roles, speaker/authority, polarity, target, temporal scope, action verb schema, typed arguments, preconditions, expected result or operation receipt. Its docstring explicitly says “one fountain output.”

The module's parent README (`decryption/README.md`, blob `7fbb2b0e0a31a006a97a9160810e8444d2aca1d8`) calls the folder a “Probe and analysis subsystem” and says these tools characterize cognition from outside; they “do not drive the live fire loop.”

`decryption/probe_runner.py` (blob `e15680e0deee755d0d7365de2b55ce7d542626c8`) imports `classify_text`, waits for a new `fountain_insight` belief after changing probe conditions, classifies the generated output and stores `output_template` plus `output_register` in `probes.db`. `decryption/atlas_builder.py` (blob `065a27fa55d948a1224ea7b0b423d6b6ed5d9f75`) aggregates those probe results into a condition × output-opcode probability matrix. These are experimental observation instruments, not a live language-to-operation route.

A source check of current main's principal entry points `run.py`, `gui/server.py` and `theory_x/stage6_fountain/generator.py` found no `decryption.classifier`, `classify_text`, `classify_batch` or `output_template` references. The decryption README independently documents the separation. The live chat route remains raw prompt → ToolCaller → ToolRegistry → ToolResult → voice prompt; it does not call this classifier.

## 3. Implication for the “ACTION” bridge

The most tempting bridge is `COMMITMENT_SINGULAR`, which the historical taxonomy describes as a user-input-grounded ACTION sub-opcode. But the source material contains only about two fires and they are reactive chat utterances, not a typed operation language. In the current runtime, the commitment ledger is NEX-authored: it parses NEX/fountain sentences into commitments; user “I will …” statements do not create a user commitment, apart from a narrow counterparty-release path. The ledger's negative-polarity collision has already been characterized in PR #508. This is an adjacent sentence-to-typed-claim precedent, not proof of human-sentence-to-machine-operation compilation.

Accordingly:
- The opcode taxonomy is a real **semantic research map** of NEX-generated sentence forms.
- The current classifier is a real **post-hoc labeling tool** for generated Fountain output and probe experiments.
- The current ToolCaller is a narrow **incoming sentence → capability selector** for a few bounded tools.
- None of these, alone or in the observed current source connections, is a shared bidirectional Sentence Code contract from arbitrary human sentence to typed operation and verified result.

## 4. What this changes in the locator conclusion

The earlier “Sentence Code remains NOT LOCATED” wording needs precision, not withdrawal. There is a located NEX-native opcode research lineage and an extant classifier implementation. What remains **NOT LOCATED** is the owner-authoritative, machine-readable Sentence Code grammar/schema that:
- defines input human-sentence interpretation (including speaker/authority, polarity, speech-act, target and temporal scope);
- binds semantic roles/arguments to typed operation kinds;
- declares validation/precondition and approval requirements;
- links a proposal to the existing capability registry and actual execution receipt;
- allows final-answer/effect verification without making interpretation or Mind Aspects an authority gate.

The research archive's own README says runtime engineering waits until the protocol is mapped in NEX-native grammar. No schema or operation interpreter was identified in this archive or the current classifier. Do not invent it or replace it with a new class while the exact owner-authored artifact is still unlocated.

## Evidence and governance

This is remote source inspection of tracked files in two public repositories. It does not establish current host activation, runtime use of the decryption tools, LLM uptake, or a behavioral effect. The historical corpus counts describe the archived dataset and are not claims about current NEX operation.

No code, tests, prompt, schema, flags, thresholds, authorities, host state, frozen specification, roadmap or verified-defect status changed. No PR merged. Mind Aspects remain interpretive cognition; the Tibetan mind map remains descriptive and cannot gate, score, block or veto operations. Phase 0 / Gate 0 remains pending.
