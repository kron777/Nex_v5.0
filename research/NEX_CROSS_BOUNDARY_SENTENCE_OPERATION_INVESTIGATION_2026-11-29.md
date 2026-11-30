# Cross-boundary causal investigation: human sentence → machine effect (29 November 2026)

**Revisions:**
- source `main` `b0b1171d`, with the PR stack up to #505 `997d8dac` (it adds tests only);
- docs base #506 `a7f06a8e`.

**Phase 0 only.** No runtime, prompt, schema, flag, threshold, authority or host change.

**Evidence labels:**
- SRC = source read;
- EXP = scratch experiment against the real code, not committed;
- TEST = committed test;
- CI = exact-head workflow.

**Interpretation boundary:** Mind Aspects interpret; the Tibetan map is descriptive only.

## 1. Every path found where a human (or NEX) sentence causes a machine effect

| # | Input | Interpretation and selection | Typed representation | Capability / approval | Execution | Result capture | Feedback | Persistence and later readers |
|---|---|---|---|---|---|---|---|---|
| P1 | user chat sentence | `ToolCaller.should_use_tool()`: lexical and ordered (math → beliefs → URL → coin) | `build_tool_kwargs()`, e.g. `{"code": "print(<expr>)"}` | registry AST/domain allowlists = capability validation; **no approval** | `ToolRegistry` | transient `ToolResult` | `build_tool_prompt()` → `belief_text` → user-role prompt | `messages.tool_used` (name only, on success); optional trace (default off). **No verification** |
| P2 | user sentence in an **admin** session | `_CP_RELEASE` lexical phrase + ≥ `min(2, \|topic\|)` topic words | none (regex + token set) | admin-session flag only; **no approval or confirmation** | `record_release(…, "counterparty")` | `release_ref = chat:<id>` | none to the user | commitment `released_by`; the reconciler resolves `released` (zero valence); counts in `release_rate()` |
| P3 | NEX utterance (Fountain or chat) | `_COMMIT` "I will …" + deadline parse → frozen claim; `_RELEASE` (includes bare "I won't" / "I will not") + topic overlap → self-release | frozen `claimed_state` JSON (obligation, discharge kind, topic, deadline) | none needed (own claim) | `_record()` / `record_release()` inside one `scan()` transaction | row + `release_ref` | none | expectations ledger → `reconcile()` → `evidence()` → `adjudicate()` → `_resolve()`; `event_valence`; `release_rate()` canary |
| P4 | user sentence | Mind Aspect stance producers, e.g. `compassion.stance_for(message, writer)`, `affect_carry.stance_for(…)` | none | flag + admin | **writes state as a side effect of interpretation** (PR #491 slot matrix) | — | the stance text in the prompt | the persisted level / carry read on later turns |

P1 is test-verified end to end for arithmetic (#503) and for web_fetch transport (#505). P2 and P3 are newly characterized below (EXP).

## 2. Findings

**F1. Same-utterance self-cancellation (EXP; mutations MR1/MR2 caught).**
- *Mechanism:* `scan()` records an utterance's commitments and then runs `_RELEASE` matching on the same text, in the same transaction.
- *Effect:* "I will reflect on the threshold problem by tomorrow, and I won't rush it." creates the commitment and releases it immediately. The utterance's tokens are exactly the frozen topic, and "I won't" matches `_RELEASE`. The reconciler then resolves it `released`.
- *Control:* the same sentence without "I won't" stays open.
- *Nature:* two individually reasonable lexical rules interfere. The intended semantics are UNKNOWN.

**F2. A rhetorical negation releases (EXP).** A later NEX thought, "I won't stop thinking about the threshold problem.", releases the commitment, although it expresses the opposite intent. Control: "I won't stop thinking about patience." (no topic overlap) does not.

**F3. An operator aside releases an operator-owed commitment (EXP; MR3/MR4 caught).**
- *Effect:* "Don't worry about lunch; the threshold problem still matters to me." releases a commitment to the operator.
- *Controls:* a non-admin user cannot release.
- *What this is:* a narrow human-sentence → durable-state-mutation path with lexical selection and no approval or confirmation step. It is a second human-command path besides P1.

**F4. Lineage asymmetry (SRC).**
- A release records the triggering utterance (`release_ref = fountain:<id>` / `chat:<id>`).
- A discharge records only `{examined, discharged, kind}`. `evidence()` knows which thought matched, but drops it.
- A confirmed verdict is therefore not traceable to its evidence.

**F5. One unvalidated heuristic automated in several consequential decisions (SRC).**
- Topic overlap ≥ `min(2, |topic|)` decides discharge (`evidence()`) and release (`_release_matching()`).
- The rule is implemented twice, separately.
- Its sibling, ToolCaller's ordered lexical selection, shadows URL fetches behind math keywords (INDEX §140).

**F6. Downstream of releases (SRC).**
- Released commitments never breach, so they never reach `affect_nudges`.
- They count toward `release_rate()`, whose flag (≥ 10 terminal, ≥ 50% released) is the canary for "breach never fires". F1 and F2 can inflate that canary without any real withdrawal.

**F7. Negative censuses (SRC). The G-77 pattern does not recur at these surfaces:**
- `getattr`/`hasattr` on AppState for attributes the class does not define: 3 hits, all dynamically assigned or on a different object;
- `except AttributeError` in production code: 2, both benign (an optional thermal sensor; a watcher tool);
- the G-77 class hides behind broad `except Exception` around collaborator calls instead, as in PipelineHooks and the consolidator.

**F8. No verification join for user operations (SRC).**
- The expectations ledger verifies claims only from a closed set of five NEX-internal producers (`expectations.py:107-113`), dispatched by table name.
- No user-sentence operation (P1, P2) produces a claim that any verifier reads.

**F9. Latent mis-adjudication trap for any new producer (SRC).**
- `reconcile()` dispatches evidence with an if/elif chain: `self_predictions`, `world_predictions`, `predictions`, `commitments`, then `else: _evidence_owned(cx, rid)` (`expectations.py:409-430`).
- `_evidence_owned()` reads `owned_belief_expectations` by the same numeric id.
- So adding a producer to `PRODUCERS` without its own dispatch branch would adjudicate it against an unrelated owned-belief row, or raise when none exists.
- Not live today, because all five producers are handled.
- This is direct evidence for the §4 experiment: a verification join cannot be "a producer entry only".

## 3. Recurring structural weaknesses (pattern study)

| Question | Evidence today |
|---|---|
| Tests verify helpers, not production wiring | G-77: 15 test files built consumers on raw Writers; boot-order mutations M12/M13 survived until a pin existed |
| Incomplete wrappers or adapters | `TaggingBeliefWriter` surface grew reactively (May; 27 Nov; 28 Nov), and `transaction` is still missing |
| Two correct paths interfere | F1 (commit vs release in one utterance); G-77 tier-8 (retire vs demote); #459 (tool executes, then the gap gate refuses) |
| Information upstream but missing downstream | F4 (discharging thought); `ToolResult.input` dropped by the formatter; tool arguments and results not persisted |
| A test passes without proving intent | #504's `result["violated"] == 0` (cannot fail); #503's `555` is the stub's text |
| Assumptions automated before validation | F5: one lexical overlap rule in discharge, release and (sibling) tool selection |
| Duplicated abstractions | F5: the overlap rule is implemented twice |

## 4. Sentence → operation: conclusion in the bias-safeguard format

**Question:** can NEX's existing parts compose into sentence → typed operation → capability validation → approval → execution → verified result?

1. **Strongest case for possibility.** Every stage except approval already exists somewhere in NEX:
   - typed inputs (`build_tool_kwargs`);
   - capability validation (AST and domain allowlists);
   - execution (`ToolRegistry`);
   - result capture (`ToolResult`);
   - durable frozen claims with positive-evidence verification and an append-only verdict ledger (commitments → expectations);
   - a parent-linked trace substrate (`nex_causal_trace/v1`).

   Composition, not invention, could close most of the chain without a second store. Learned interpretation (embedding classifier, Mind Aspects) could also supply richer candidate operations than regexes. This option should not be discounted because it is unconventional.
2. **Strongest case against.**
   - Each adapter is lexical and local.
   - The stages share no representation.
   - Approval exists nowhere.
   - Verification exists only for NEX-authored claims, with a lexical criterion that F1–F3 show can invert meaning.
   - Interpretation faculties already mutate state as a side effect (P4), which complicates a clean separation of interpretation from operation.
   - The user-designated canonical Sentence Code is NOT LOCATED in this repository.
3. **Evidence available:**
   - #503: arithmetic end to end;
   - #505: transport;
   - #504: reconciler verdicts;
   - #491: chat-turn lineage and the slot matrix;
   - today's controls and mutations (EXP).
4. **Missing evidence:**
   - the canonical Sentence Code location (possibly the separate Sentience 5.5 repository, which this session cannot access);
   - an approval contract;
   - verification criteria for user operations;
   - host runtime and model uptake.
5. **Discriminating experiment (smallest, test-only):**
   - in temporary databases, register a *test-local* claim producer for the #503 arithmetic operation ("the reply will contain the tool result");
   - run the real `reconcile()` adjudication path against the persisted reply row.

   If adjudication generalizes with a producer entry, an evidence function and a dispatch branch (F9 shows the branch is required), the existing ledger is a viable verification join. If it needs schema or semantic changes, that is evidence against reuse. No runtime wiring is involved.

**Conclusion:**
- The next genuinely missing connection is **the join between a user-sentence operation's result and any verifier**, together with the absent approval stage. It is not a new feature.
- Milestone 2 of INDEX §119 (locating the canonical Sentence Code) remains the governing unknown. It now depends on an external input.

## 5. Challenges to the co-investigator's conclusions (each with the resolving source or experiment)

- **C1. INDEX §119 "Sentence-to-machine 20% (1/5)".** Milestones 3–5 are defined relative to the NOT-LOCATED artifact, so the bar cannot move while narrow chains already run end to end (P1; F3).
  - *Proposal:* split the metric. (a) artifact location; (b) per-stage evidence for each existing adapter.
  - *Resolving input:* founder confirmation of what "Sentence Code" denotes.
- **C2. #503 / Supplement 60 "a NEX-authored obligation tracker, not a human command compiler".** Partly overstated: P2/F3 is a narrow human-command path that mutates durable state.
  - *Resolving:* commit F3 as a characterization test.
- **C3. #504 "explicit denial confirmed".** Under the implemented model (verbs are stop-words; a topical thought is the act), the denial is itself topical thought. This is contract ambiguity, not a demonstrated false confirmation.
  - *Resolving:* the founder's semantics for `think` discharge.
- **C4. #505 "the page is not allowed to replace the system-role message".** True, but the more consequential placement is under `"Your interior right now:"` (INDEX §140).
  - *Resolving:* a live-model uptake experiment, which belongs to Phase 1 or authorised host work.
- **Self-challenge.** Today I asserted, and then disproved:
  - "reflect" being a topic token;
  - G-77 docs belonging in #496;
  - my test file covering production wiring.

  Each was caught by a control, a trial merge or a wiring mutation.

## 6. UNKNOWN

- the intended semantics of "I won't" in a commitment-bearing utterance, and of counterparty asides;
- whether releases should require confirmation;
- whether discharge should record its evidence;
- the approval contract for user operations;
- the canonical Sentence Code location;
- host frequency of P2/P3 events and live model uptake.
