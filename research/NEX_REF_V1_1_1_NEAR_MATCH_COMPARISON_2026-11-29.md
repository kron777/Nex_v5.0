# ReF v1.1.1 source comparison — bounded conversational pipeline, not Sentence Code
29 November 2026

**ReF repository snapshot:** kron777/ReF-v1.1.1 main at 0afd8c2b79011138094f1dbc04759c73a4ae97e7.
**Paths inspected:** README.md, interactive.py, cognition/pipeline.py, cognition/conversational_role.py, cognition/salience.py, cognition/confidence.py, cognition/identity.py, cognition/meta_boundary.py, cognition/governor.py, llm/bridge.py, memory/memory_store.py.
**Disposition:** read-only comparison. No source or runtime change in ReF or NEX.

## 1. What ReF actually represents

The README describes ReF v1.1.1 as a bounded conversational interface over a local Ollama model and explicitly says it is not agentic. Its current architecture is:

interactive.py
  -> cognition.pipeline.run_pipeline(raw_user_input)
  -> normalize_text
  -> classify_role
  -> assess_salience
  -> estimate_confidence
  -> construct conversational constraints
  -> enforce_identity
  -> llm.bridge.call_llm
  -> apply_meta_boundary
  -> return final text

The structured output of early stages is a response-control dictionary containing role, confidence, semantic_budget and allow_speculation. It steers response composition and boundary rules. It is not an operation request.

The LLM bridge constructs a system/user chat payload and invokes the local Ollama CLI. The meta-boundary and governor inspect whether the candidate response is admissible; they do not authorize external machine operations.

The README explicitly describes the system as not autonomous. The inspected source tree has no typed action/operation request, capability registry, approval receipt, executor or operation verifier.

## 2. Why this is not the user's Sentence Code

ReF is useful comparative evidence for a disciplined separation of raw language, conversational classification, salience/confidence, response constraints, model call and output boundary. But its representation answers: “How should this input be answered as a conversation?” It does not answer: “What typed machine operation does this sentence request, which capability can perform it, who approves it, and how is its result independently verified?”

Do not transplant ReF's response-control dictionary as NEX's operation schema. It lacks operation identity, typed arguments, target capability, preconditions, side-effect semantics, approval/authorization and execution/verification contract.

## 3. Locator consequence

This closes another plausible adjacent repository, not the Sentence Code question. The canonical user-confirmed Sentence Code remains NOT YET LOCATED by authoritative path, schema/version, producer and consumer. ReF does not change the classifications in §83.

## 4. Reusable comparison lesson

A structured control dictionary does not become an operation language merely because it is derived from a user sentence and then influences a machine. Classify every intermediate representation by its actual consumer and consequence: response framing, retrieval, safety/refusal, operation proposal, capability validation, approval, execution or verification.

No runtime, test, flag, host or action-authority changes. Phase 0 / Gate 0 remains.
