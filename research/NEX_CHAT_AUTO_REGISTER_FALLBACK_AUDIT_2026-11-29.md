# Chat AUTO register fallback — source and route-contract audit

**Source snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Question:** what does the chat UI's `AUTO` register choice actually select?  
**Scope:** source inspection and comparison with existing isolated route characterization. No runtime, UI, prompt, policy or host change.

## Actual UI → route path

1. `gui/templates/index.html` renders the first chat-register option as `<option value="">AUTO</option>`. It is the first option and has no explicit `selected` attribute, so the fresh HTML select starts on that empty-valued option.
2. `gui/static/app.js::sendChat()` reads the select value into `reg` and sends `register: reg || undefined`. An empty AUTO value therefore omits the register field from the JSON request.
3. `gui/server.py::api_chat()` reads `register_name = payload.get("register")`. With no explicit register, it chooses `by_name("Philosophical")` before falling back to `default_register()`.
4. The adjacent source comment explicitly records the override: “EDIT A 2026-05-29: default chat to Philosophical (probe-quality richness).”
5. `voice/registers.py::default_register()` returns `CONVERSATIONAL`; `classify()` is still a stub that also returns `CONVERSATIONAL`. Neither is called by this route's no-register branch.
6. `gui/server.py` defines `_ALLOW_THIN_REGISTERS = {"Philosophical"}`. The gap gate skips its minimum-belief refusal when the selected register is Philosophical. Therefore the AUTO → omitted field → Philosophical fallback also takes the Philosophical thin-belief exemption.

## Evidence level

- **Source-confirmed:** HTML label/value, client request serialization, API fallback, helper defaults/classifier stub, and the register-specific gap-gate exemption.
- **Route-characterized elsewhere:** PR #495's default-register control records that a chat request with no explicit register resolves to Philosophical and reaches the model with zero beliefs because Philosophical is exempt. PR #491's route-lineage fixture likewise omits the register and exercises the default path.
- **Not established:** whether the founder intends AUTO to mean “always Philosophical,” “choose by current intent,” or “use Conversational fallback”; whether the UI sets the register through any external runtime script not present in this inspected template/app code; live user frequency and behavioural effect.

## Disposition

This is a **UI label ↔ server fallback contract ambiguity**, not a selected defect. The server comment suggests the Philosophical default was intentional. However, the label AUTO and the helper's Conversational default communicate different semantics, and the route does not run the existing classifier. The practical consequence is also material: the default UI path receives the Philosophical thin-belief exemption, whereas explicit Technical/Analytical/Conversational requests can be subject to the graph-gap gate.

Do not change the register default, classifier, UI label or gap-gate exemption in Phase 0. Record the decision required for a future founder review:

- retain the existing fixed Philosophical default and rename the UI option to make that explicit;
- implement a real automatic intent classifier with defined fallback semantics; or
- use the documented Conversational default when the UI sends AUTO.

These options have different cognitive/prompt and refusal semantics; none is selected here.

**Method lesson:** trace the blank/default value through the actual browser serialization and API fallback. A UI label is not proof of a classifier, and a helper's default is not proof that every caller uses it.


## Historical design context — intent and later counter-evidence

The fixed Philosophical fallback was an explicit 29 May 2026 choice, not an accidental consequence of the helper default. Commit `b4883ed7d85d` replaces the previous `_executive.select(prompt, session_id=...)` branch with `by_name("Philosophical")` when the request omits a register. Its accompanying simplification plan records “PHILOS register depth (the one robust quality lever)” and lists “the instruction-routing fix + Philosophical-default” among that session's wins. It says the explicit dropdown still wins.

A later, separate Fountain experiment on 3 June 2026 (commit `1151e439093d`, report included in that commit) found a register-direction effect in the **Fountain fire path**: repeated Philosophical self-nature framing was associated with narrow, recurring self-existence output when fed varied hot beliefs; a gated SYNTH_EMIT path using Conversational and an explicit outward synthesis prompt produced cross-domain outputs across eight fires. This is not a chat-route A/B and does not prove the chat default is harmful. It is counter-evidence to treating Philosophical as universally richer for every task; register direction changes what the same model is invited to do.

**Reconciled disposition:** the chat default was intentional in its original context, but the AUTO label still does not mean intent classification, and the present code still bypasses `ExecutiveControl.select()`. The later Fountain experiment supplies a reason to review context-specific register choice rather than promote one register as universally best. No chat or Fountain register change is selected. The historical test and the later Fountain evidence must not be conflated into a single causal claim.


## Membrane register-hint cross-check

The normal route also invokes `MembraneState` / `QueryRouter`, so I checked whether it replaces the initial fallback. It does not select an alternative register:

- `QueryRouter._outside_route()` returns `register_hint=None`.
- `QueryRouter._inside_route()` returns `register_hint="philosophical"`.
- `gui.server.api_chat()` only applies `register_override` when `register_name` was omitted. Therefore both route sides leave the initial `Philosophical` selection intact.

This is source-confirmed for the current router; it narrows the ambiguity. AUTO still doesn't mean an intent classifier, and Membrane side doesn't cause a non-Philosophical selection. The new PR #497 route test exercises a real OUTSIDE Membrane path; the INSIDE return contract is source-inspected and yields the same register. No route or classifier change is selected.


## Exact-head route test — AUTO through real OUTSIDE Membrane (29 November 2026)

PR #497 now includes `tests/test_chat_auto_register_fallback_characterization.py`. The final test uses the real BeliefRetriever, MembraneState, QueryRouter and SelfModel. Its query contains only synthetic tokens and is explicitly asserted OUTSIDE; the real retrieval set is asserted empty. It sends POST /api/chat with the register omitted, matching the browser's empty AUTO serialization. The router OUTSIDE hint is None, so the initial Philosophical fallback remains; the route reaches the deterministic model because Philosophical is in the thin-register exemption. The helper default and stub classifier are separately asserted to be Conversational.

Exact-head workflow `46302088104` on `961f317201396716a491984605e1669f6aefaf36` passed: **3,084 passed, 7 skipped, 5 xfailed, 86 subtests passed**; the disposable sandbox probe passed and the full baseline was OK. This confirms the route consequence under the controlled zero-retrieval fixture. It does not establish live frequency or decide whether AUTO should mean fixed Philosophical, real automatic classification, or Conversational fallback. The fixed default's May design intent and June Fountain-only counter-evidence remain separate context, not a chat A/B. No UI, register, classifier or gate change is selected.
