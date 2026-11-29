# NEX typed near-matches — ThoughtPacket and commitment ledger are not operations
29 November 2026

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.
**Paths inspected:** `theory_x/stage_gate/coherence_gate.py`, `theory_x/stage3_world_model/synergizer.py`, `theory_x/stage6_fountain/crystallizer.py`, `theory_x/stage2_dynamic/crystallization.py`, `theory_x/stage_counterfactual/counterfactual_node.py`, `theory_x/stage_world/commitments.py`, `theory_x/stage_world/expectations.py`, `run.py`, `gui/server.py`, `tests/test_coherence_gate.py`, `tests/test_commitments.py`.
**Disposition:** read-only source trace; no test run or code change.

## 1. ThoughtPacket — typed substrate ingress, not an action request

The current `ThoughtPacket` dataclass in `coherence_gate.py` contains:
- `content: str`
- `source_node: str`
- `confidence: float`
- optional `branch_id`
- `metadata` dictionary

There is no operation ID, verb/opcode, argument schema, target capability, precondition, side-effect class, idempotency key, approval requirement, approval receipt or execution/verification contract.

### Actual producers and consumers

The inspected call sites create packets from NEX-generated or internally retrieved candidate content:
- Fountain's `FountainCrystallizer.crystallize()` wraps its generated thought with source `fountain`, confidence `0.70`, and the hot branch.
- Stage-2 `Crystallizer._write_belief()` wraps a Bonsai-derived content string as `stage2_crystallization`, confidence `0.15`.
- Stage-3 `Synergizer.synthesize()` wraps the synthesis of two existing beliefs as `synergizer`, confidence `0.65`.
- Stage `CounterfactualNode._process_one()` takes a candidate already fetched from beliefs and scored by `RefinementEngine`, then wraps it with source `counterfactual.<problem_id>`, candidate confidence, branch ID and problem/score metadata.

These packets are consumed by `CoherenceGate.check()` before the corresponding thought/belief is written. The relevant tests prove this boundary: a REJECT prevents the Fountain/Synergizer/Stage-2 belief write; ACCEPT allows the Fountain write. Counterfactual ACCEPT causes a belief insertion. The gate's decision therefore controls **substrate admission of generated/retrieved thoughts**.

### Why it is not an approval gate

`GateOutcome.ACCEPT` means the candidate passed the CoherenceGate's current belief/goal/problem checks and may proceed to the associated substrate path. It does not mean a capability is authorised or an external action approved. `REJECT`, `HOLD` and `RESHAPE` likewise describe thought-processing/holding behavior, not machine-action permission.

There is a particularly important failure semantic: `CoherenceGate.check()` catches evaluation exceptions and returns `ACCEPT` with reason `gate_error_fallback`, explicitly to preserve availability. That may be an acceptable substrate-ingress policy under its own contract; it is incompatible with an action-approval boundary, where failure must not silently grant execution authority.

The packet fields are consumed as follows in the inspected gate: content is evaluated and preview-logged; source_node is used for throw-net self-loop exclusion and logging; confidence supports a problem-connected narrative write and is logged; branch_id is logged; metadata can provide a bounded reshape hint/depth. None creates an executable operation.

## 2. Commitment parser — NEX-authored obligation ledger, not user intent

`stage_world.commitments.parse(text, made_at)` recognises a narrow set of first-person commitment/intention patterns such as unhedged “I will … by <explicit time>”. It produces a row-like structure with:
- kind `commitment` or `intention`;
- statement and obligation;
- discharge shape (`think`, `speak` or `uncheckable`);
- explicit deadline (if present);
- named counterparty and hedge marker.

This is a record of what NEX herself said she would do, with a frozen-at-made basis; it is not a general user-sentence grammar, command schema or capability invocation.

`scan()` reads Fountain thoughts and chat messages. It parses only `role == "nex"` utterances. A user message is considered only when it comes from an admin session and matches a release phrase for an already-existing commitment; it does not parse a human user's request into an operation. The reconciler in `expectations.py` later reads commitment rows and evaluates evidence. It does not run the parser on the user's current sentence.

### Lifecycle and flag caveat

The module docstring says the parser is dark by default behind `NEX5_COMMITMENTS=1`, and `enabled()` returns that environment predicate. However, the inspected `scan()` entrypoint does not itself call `enabled()`. A direct caller can invoke `scan()` irrespective of that helper. The bounded search of `run.py`, `gui/server.py`, `world_loop.py` and `expectations.py` found no production caller that invokes `commitments.scan()`: the expectations path consumes existing rows via `ingest()` and `evidence()`. Tests call `scan()` directly with temporary stores. Thus there is no evidenced current live scan wire; the guard-coverage issue is an API/lifecycle contract question if a caller is ever introduced, not proof of a current host effect.

## 3. Sentence-to-operation locator consequence

These two structures are not substitutes for the existing user-confirmed Sentence Code:

- ThoughtPacket is downstream, NEX-originated/internal thought ingress into the belief substrate.
- Commitment records are downstream, NEX-authored obligation tracking with evidence-based reconciliation.
- Neither parses a user sentence into a typed operation which a capability validator/approval/executor consumes.

The distinction to preserve is **thought admission** versus **obligation accounting** versus **machine operation proposal and execution**. In particular, do not reuse CoherenceGate ACCEPT as action approval, and do not treat a NEX-authored commitment as an executable command.

Canonical Sentence Code path/schema/producer/consumer remains NOT LOCATED; no absence claim follows from these near-match checks.

## 4. Next evidence step

Continue following the original user-authored source pointer for Sentence Code. When found, trace its actual producer, type/version, provenance, consumer and any extrapolator relation. Do not create an operation object by copying ThoughtPacket or commitment row shapes.

No runtime, database, test, prompt, tool allowlist, feature flag, mind map, action policy or host state changed. Phase 0 / Gate 0 remains.


## 4. Follow-up lifecycle correction — production caller found

The earlier bounded search conclusion that no production caller invoked `commitments.scan()` is superseded by tracing the enclosing background loop and tracked launcher in current NEX main snapshot `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

- `run.py:646-650` starts `SelfPredictionLoop` when `NEX5_SELF_PRED=1`.
- `theory_x/stage_world/self_prediction.py:1184-1194` calls `commitments.scan()` from `SelfPredictionLoop.tick()`, guarded by `commitments.enabled()`.
- `nex_keepalive.sh:218-225` sets both `NEX5_SELF_PRED=1` and `NEX5_COMMITMENTS=1`.

The parser is therefore source-reachable and armed by the tracked launcher. This is not live host observation: current host process, environment and deployed revision remain UNKNOWN. The parser still only parses NEX-authored `role == "nex"` utterances; admin-user messages may release an existing commitment, but are not parsed into a new machine operation. It is not the user Sentence Code. The comment describing commitments as “dark” is stale relative to the tracked launcher.

**Method lesson:** search indirect/background-loop callers, start gates and launcher environment assignments before classifying a function as uncalled. Distinguish source reachability from actual host activation.
