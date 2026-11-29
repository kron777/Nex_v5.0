# NEX SelfMindView intentions — internal state snapshot, not user-sentence operation code
29 November 2026

**Source snapshot:** NEX main at b0b1171dce7757daa20ce1f417de2530b789b6cc.
**Paths inspected:** theory_x/stage_tom/self_mind_view.py, theory_x/THEORY_OF_SELF_PROTOCOL.md, run.py, gui/server.py, tests/test_self_mind_view.py.
**Disposition:** source-only; no tests executed or runtime changed.

## 1. Actual ownership and lifecycle

run.py imports SelfMindView, constructs it with the dynamic writer/reader, beliefs reader, conversations reader and optional DriveEmergence, passes it to _own_and_start(..., "start_loop", "stop"), and logs “autonomous cycle every 300s”. It then assigns the same object to AppState.self_mind_view. gui/server.py calls current_summary() when the object is present and appends non-empty output to belief_text under “Current cognitive state:”.

Thus this is more than a protocol type or isolated helper: there is a real producer/lifecycle and a model-facing consumer path. The test suite checks protocol conformance, tick interval, state shape, intentions keys, snapshot persistence, JSON validity and summary shape. The bounded suite does not test the full GUI route's SelfMindView prompt injection.

## 2. What “intentions” means in this implementation

SelfMindView._aspect_intentions() does not parse the current human sentence. It reads:
- the most recently touched open row from conversations.open_problems (state='open');
- the active drive row from conversations.drives (id=1), containing topic and drive_strength;
- counts of open problems and active drive.

It returns current_problem, current_drive and intentions_sample entries typed as “problem” and “drive”. These are current internal obligations/focus indicators from existing NEX state. They are not user-supplied intents, action verbs, machine opcodes, operation arguments or capability requests.

The surrounding THEORY_OF_SELF_PROTOCOL.md describes this as self-state over beliefs, intentions, knowledge, uncertainty and attention. It says the underlying state remains in the existing databases; SelfMindView is a queryable projection/snapshot, not a new authoritative store.

## 3. Synthesis-path classification

SelfMindView is a genuine model-context contribution:
- **Producer:** open-problem and active-drive rows.
- **Schedule:** autonomous 300-second snapshot loop started by run.py.
- **Consumer:** gui/server.py current_summary() injection into belief_text.
- **Purpose:** describe NEX's own current cognitive state to the responding model.

It does not accept or parse a human sentence as its primary input. It does not output a typed operation proposal, call ToolCaller, validate a capability, request approval, execute an action or verify an external effect. Its “intentions” label must not be mistaken for user-intent decoding or operation representation.

## 4. Implication and next step

Keep SelfMindView in the architecture as an internal-state representation; do not repurpose its intention snapshot as Sentence Code. If the canonical Sentence Code is eventually located, the two may be useful adjacent context—current internal focus and decoded user meaning—but any relationship must be established by its actual contract.

Canonical Sentence Code remains NOT YET LOCATED. No runtime, test, flag, database, host or action-authority change; Phase 0 / Gate 0 remains.
