# Cross-repository Sentence Code near-matches — Eunoia, NEX v4 response intent, and v5 research opcodes
29 November 2026

## Source snapshots

- NEX v5 main previously inspected at b0b1171dce7757daa20ce1f417de2530b789b6cc.
- NEX v4 historical snapshot: f5c4bac0ca12d1099993937926dbf4dee2ae83ea.
- kron777/Nex_v5.0_research main: b9ca75d8076d09b9facd338fb7801932d986b3d3.

This is a bounded source-history comparison. It does not establish founder authority for any research artifact, does not reopen frozen V2.1, and does not change runtime code or tests.

## 1. NEX v4 Eunoia — semantic belief translation, not operation compilation

Historical eunoia.py describes itself as a “Human-Machine Translation Layer” with three modes:

- **COMPRESS:** compresses a collection of NEX belief statements into a human-readable summary, translating selected internal terms.
- **EXPAND:** maps human-query concepts and extracted keywords to NEX belief topics, retrieves matching high-confidence beliefs and returns a dictionary containing query, activated topics, keywords, matching beliefs and count.
- **BRIDGE:** rewrites selected NEX-internal terms in an already-generated response to make the response more understandable to a human.

That is a semantic translation between human language and NEX's belief graph / response vocabulary. EXPAND is the closest input-side candidate, but its output is a belief-activation/retrieval bundle, not an opcode, typed operation, capability request or action plan. COMPRESS and BRIDGE are response-side text transformations.

The Eunoia module header claims wires into NRP, the soul loop and NBRE. A bounded source check searched the active historical nex_api.py, nex_response_protocol.py, run.py and selected nex/ modules (agent_brain.py, agent_dialogue.py, cognition.py, nex_cognition.py, nex_voice.py, nex_kernel.py, nex_llm.py). No Eunoia import or calls to expand_query, compress_beliefs or bridge() were found in those checked files. This is bounded negative evidence, not a complete repository-wide proof that no historical caller existed.

## 2. NEX v4 response intent and refusal guard — two different classifications

Historical nex_response_protocol.py::classify_intent(query, prior_intent) returns response-purpose labels such as identity, epistemics, comparative, relational, challenge, consciousness and introspective. generate(query) invokes this classifier internally; the result feeds response framing, belief retrieval and token-budget decisions. It is not an executable action representation.

Historical nex_intent_guard.py::classify_intent(text) is a separate regex classifier for capability/action requests. It returns a dictionary with kind (conversation/action_request/capability_query), within_capability, a category and confidence; capability_refusal() formats an honest refusal. It does not extract typed arguments, select an authorised executor or issue an operation receipt. The documented usage is a proposed/consumer pattern; the bounded inspection did not establish that this guard is called by the active v4 nex_api.py path.

Historical nex_response_router.py defines BeliefHit, RouteInput(query, beliefs, intent, source, history_hint) and RouteDecision(tier, reason, score_dict, composed_text, llm_config). It routes a response into a Python composer, light LLM path or full LLM path. Those typed structures describe response assembly, not a machine operation to execute.

## 3. NEX v5 research corpus — cognitive sentence grammar, not user command language

The separate kron777/Nex_v5.0_research repository explicitly describes itself as a corpus-decryption/protocol-mapping project. Its README's principle is to decrypt/map the corpus before modifying NEX runtime. It is a research corpus, not the v5 runtime package.

- A5_sentence_skeletons.txt identifies 238 grammatical skeletons after replacing content words in fountain_insight sentences with blanks (for example, “the _ between _ and _”). It characterises the statistical grammar of NEX-generated Fountain sentences; it does not define the grammar of human requests or machine-operation arguments.
- nex5_opcode_verification.txt maps recurring generated utterance forms to proposed cognitive functions: SENSE_OBS/OBSERVE, ABSTRACT_NOMINAL/INTROSPECT, SIMILE/TRANSLATE, DIALECTICAL/HOLD_CONTRADICTION and QUESTION/UNRESOLVE. This is a classifier for NEX-generated thought language, not a command parser.
- Phase1_ACTION_decryption.txt reports that all eight Fountain fires previously labelled ACTION were false positives under the then-current _ACTION_VERBS regex; the observed action-verb patterns largely came from chat responses, with many being declarative “I am” / “I don't” forms. The document explicitly says genuine ACTION output was not found in the 245-fire Fountain corpus. Thus the label ACTION should not be read as evidence of executable action syntax.
- Phase2_TRANSLATE_note.txt says TRANSLATE was not a distinct classifier category in that analysis; the proposed translation function was associated with SIMILE. This is another reason not to infer an executable opcode from the label alone.
- decoder_brief_schemas.txt and decoder_brief_codepaths.txt describe Fountain-fire, belief-store and telemetry structures and their code paths. They do not define a typed operation envelope for human input.

This corpus may still be valuable to the goal of connecting human language with NEX's internal cognitive representation. It must be called a generated-thought grammar/opcode research corpus, not the canonical user Sentence Code and not an executable machine-operation protocol.

## 4. Combined locator result

The checked candidates cover different domains:

| Candidate | What it represents | Why it is not yet the requested Sentence Code |
|---|---|---|
| NEX v4 Eunoia | Human-query ↔ belief-graph semantic retrieval and response translation | No typed operation / execution contract |
| NEX v4 response intent | How to frame and budget a response | Response-purpose label, not operation |
| NEX v4 intent guard | Regex classification and refusal of unsupported actions | No arguments/operation consumer; v4 active wiring not established |
| NEX v4 response router | Typed response-route records | Not an action request |
| v5 research A5 skeletons/opcodes | Grammar and cognitive-operation labels for generated Fountain thoughts | Generated output analysis, not human input command syntax |
| ThoughtPacket | Internal candidate thought admission | Belief-substrate ingress, not command |
| Commitment ledger | NEX-authored obligations and reconciliation | Not parsing the user's request into an executable operation |
| Cent v1.3 IntentEncoder | Encodes a previously collapsed decision | Downstream external prototype, not raw-sentence compiler |

No checked candidate positively identifies the canonical user-confirmed Sentence Code's authoritative NEX source path, schema/version, producer and consumer. This remains **NOT YET LOCATED**, not proven absent. The separate user-authored Development Proposal V2 and the frozen Development Proposal V2.1 must not be conflated; neither is reconstructed here.

## 5. What this means for the synthesis path

A defensible architecture must not collapse these meanings:

1. **Human sentence interpretation** — faculties may contribute cognitive interpretation.
2. **Sentence Code representation** — the existing canonical form must be located and its contract recovered, not recreated.
3. **Evidence/context** — retrieved beliefs and web content remain attributable data; external text stays untrusted.
4. **Operation proposal** — a typed request, if one is actually specified by the canonical representation.
5. **Capability validation** — independent check of operation schema, capability and constraints.
6. **Approval authority** — separate from faculties, Mind Map, workspace salience and CoherenceGate.
7. **Execution and verification** — distinct request/result/verification path.

The current bounded arithmetic/retrieval tools remain a small useful bridge, not proof that the full chain exists. No candidate here authorises expanding them.

## 6. Next evidence work

- Continue following exact source references from the owner-authored Sentence Code document or its named producer/consumer. Search by symbols and field names, not only by the phrase “Sentence Code”.
- When located, fingerprint the schema/version, producer, serializer, consumers, tests and historical decisions; then compare with the current ToolCaller boundary.
- Check whether the Nex_v5.0_research grammar corpus is intended as cognitive interpretation or an antecedent to the canonical Sentence Code; retain the distinction until an owner-authored source states the relationship.
- Do not adapt Eunoia, NRP intent labels, the v4 guard, Sentience ACTION labels, ThoughtPacket or Cent IntentEncoder into a substitute.

**Boundaries:** no runtime code, schema, feature flag, database, test, host state, action policy or governing document changed. No behavioural experiment or Phase 1 work performed. Phase 0 / Gate 0 remains in force.


## Additional near-match found in the chat route: ProblemMemory

`ProblemMemory` is another candidate that can look like a sentence interpreter. It matches the raw user query against open-problem titles/descriptions using a two-content-word overlap rule and injects the selected record as prompt context. The route selects the first match in recency order, not a semantic best-score result. It returns human-readable context (title, description, plan, observations); it does not emit typed operations, capability IDs, approval requests or execution records. Classify it as lexical retrieval/context, not Sentence Code.


## ProblemMemory consumer distinction

ProblemMemory is a persistent open-problem ledger. Its chat-facing `find_matching()` method is lexical retrieval, but the component also supplies candidates through TimeFetch to Throw-Net and VoiceEngine, and supports a separate Fountain self-question injection/observation path. CounterfactualNode is passed TimeFetch but currently calls only its belief-retrieval method. These distinct uses do not turn the ledger into Sentence Code; the ThoughtPacket downstream of Throw-Net is a candidate-belief packet, not an external action operation.
