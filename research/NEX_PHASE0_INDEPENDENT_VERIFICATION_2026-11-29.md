# Independent verification of PRs #503–#505 and G-77 (PR #496)

**Date:** 29 November 2026. **Investigator:** Claude (independent of the PR authors' runs).

**Governance:** Phase 0 only. No runtime, prompt, schema, flag, threshold, authority or host change. Mind Aspects interpret; the Tibetan map is descriptive only.

**Exact revisions examined:**
- **Main and stack:**
  - `main` `b0b1171d`;
  - #491 `536e50a9`;
  - #503 `be856bc6` (base #491);
  - #504 `8c4fb605` (base #503);
  - #505 `997d8dac` (base #504).
- **G-77 (#496):** `b2be201a`, then `8c026da4`.
- **Docs:** #502 `a5648e35`.

**Evidence labels:**
- SRC = source read at the stated revision;
- TEST = committed test;
- EXP = scratch experiment against the real code, not committed;
- CI = exact-head workflow;
- RUNTIME = none.

## 1. Exact-head CI and local runs

| PR | Head | Exact-head workflow | Local focused run |
|---|---|---|---|
| #491 | `536e50a9` | 46303766170 success | — |
| #503 | `be856bc6` | 46305554996 success, 3,095 passed | 23 passed (`test_commitments.py`, arithmetic file) |
| #504 | `8c4fb605` | 46306417067 success, **3,096 passed**, 7 skipped, 5 xfailed, baseline OK | 22 passed (`test_commitments.py`) |
| #505 | `997d8dac` | 46306658766 success, **3,097 passed**, 7 skipped, 5 xfailed, baseline OK | 30 passed (lineage, commitments, arithmetic) |
| #496 | `b2be201a` | 46289206034 success, 3,091 passed | full baseline at `821d0be5`: 3,064 passed + the 29 environment-only failures that also fail on untouched main |

Supplements 61–62 recorded the #504/#505 runs as in progress. Both have now completed green.

## 2. PR #503: human sentence → bounded operation (A)

**Path:**
- `/api/chat` → `ToolCaller.should_use_tool()`, lexical and ordered: math, then beliefs, then URL, then coin price.
- → `build_tool_kwargs()`: a typed `{"code": "print(<expr>)"}`; the sentence itself is never executed.
- → registry AST allowlist → execution → `ToolResult`.
- → `build_tool_prompt()` → `belief_text` → user-role `VoiceRequest.prompt`.

(SRC; TEST in #503)

**New finding — selection shadowing (EXP, real `ToolCaller`):** when `_MATH_PATTERNS` matches but no arithmetic expression can be extracted, `should_use_tool()` returns `None` immediately. The URL branch is never reached.

| Sentence | Selected |
|---|---|
| `Summarize this source: https://reuters.com/…` | `web_fetch` |
| `Evaluate this article: https://reuters.com/…` | **None** |
| `What is the result of https://reuters.com/…` | **None** |
| `Explain the math in https://reuters.com/…` | **None** |

A math keyword therefore suppresses a supported URL operation. Classification:
- characterization, not a defect verdict;
- the intended precedence contract is UNKNOWN;
- it belongs with the existing lexical-boundary probe (`what is 2/11/2026?` is selected; `what is 29/11/2026?` is not).

**Result verification is absent at this boundary (SRC):**
- after execution, nothing compares the model's reply with the tool output;
- the #503 test's reply text `The result is 555.` is the deterministic stub's output, not a verified claim;
- the tool result is used only for prompt injection, `messages.tool_used` and the trace.

So the operation chain is sentence → selection → typed input → execution → result → prompt. It stops before verification, and the stage after the response is model uptake, which is UNKNOWN.

**Not Sentence Code:** the arithmetic adapter is a narrow lexical adapter. The canonical Sentence Code remains NOT LOCATED.

## 3. PR #504: commitment evidence and reconciliation (B)

**Path (SRC, at `8c4fb605`):**
- `commitments.scan()` → `parse()`, which matches NEX-authored "I will …". For the obligation "reflect on the threshold problem", the frozen topic is `["problem", "threshold"]`. The action verbs (`think`, `reflect`, …) are in `_STOP`. They choose the discharge kind (`think`) but are never part of the evidence.
- `expectations.reconcile()` → `ingest()` → `commitments.evidence(cx, id)`. That reads `fountain_events` in `(made_at, resolve_at]` and requires `min(2, |topic|)` topic tokens in any one thought.
- `adjudicate('deadline', …)`: discrepancy 0 → `confirmed`; 1 → `violated`, renamed `breached` for commitments. No evidence → `unresolved`.
- `_resolve()` persists the state and `observed_state` on both the expectation and the commitment row.

**Fixture (SRC):**
- fresh temporary `NEX5_DATA_DIR` per test;
- the outcome flags are removed;
- `NEX5_TZ` is pinned, which makes "by tomorrow" deterministic;
- `snapshot_stakes` is mocked; it does not touch adjudication;
- `scan()` and `reconcile()` are the real functions on fallback Writers. Production passes the AppState conversations Writer through `SelfPredictionLoop`.

The result does not depend on other test state.

**Negative controls (EXP, 5/5 pass on the real code):**
- topic = `["problem", "threshold"]`;
- no later thought → `unresolved` (`no_opportunity`);
- a thought with one topic token → `breached`;
- both topic nouns without any act → `confirmed`;
- a thought at exactly `made_at` is excluded by the strict `>`.

**Mutations of the real code (EXP):**

| Mutation | Caught by |
|---|---|
| MB1: window includes `made_at` | the #504 reconciler test only, via `examined == 1` |
| MB2: negation-aware selector | both tests |
| MB3: overlap never reachable | both tests |
| MB4: label verdict flipped | the #504 test only |
| MB5: breach not renamed | neither test (expected: a control) |

**Test-quality correction:**
- the #504 assertion `result["violated"] == 0` can never fail for a commitment, because the reconciler counts a commitment breach under `"breached"`, not `"violated"`;
- the discriminating assertions are `result["confirmed"] == 1` and the persisted `state == "confirmed"`;
- Supplement 61's wording "no violated expectation" should be read in that light.

**Semantic refinement (founder-owned, UNKNOWN):**
- the evidence model treats a Fountain thought that mentions the topic as the act of thinking about it;
- under that model, the denial sentence is itself a topical thought, so "explicit denial confirmed" is an ambiguity of the contract, not obviously a false confirmation;
- no negation filter or semantic judge is proposed.

## 4. PR #505: external information trust boundary (C)

**Route (SRC, at `997d8dac`):**
- `/api/chat` → `ToolCaller` → `ToolRegistry._web_fetch()`: allowlisted URL, redirects disabled, bounded body, tags stripped.
- → `ToolResult(input=url, output=text)`, a transient pairing.
- → `build_tool_prompt()`: tool name and output only.
- → appended to `belief_text` (`gui/server.py:1936-1937`).
- → `voice_prompt`, which places `belief_text` under `"Your interior right now:"` (`gui/server.py:2499`).
- → `VoiceClient.speak(…, beliefs=None)` (`:2567-2570`; the retry at `:2597` also passes `beliefs=None`).
- → messages `[system: build_system_prompt(...), user: voice_prompt]`.

**Placement detail (EXP, real route, HTTP opener mocked):**
- the hostile page text sits inside the `"Your interior right now:"` block, at offsets 0 < 56 < 177, before `"Someone has just said to you:"`;
- exactly one model request was made;
- so external content is not merely unmarked: it is framed to the model as NEX's own interior.

This is prompt placement, not model uptake.

**Mutations of the real code, all caught by the #505 test (EXP):**
- MC1: an `UNTRUSTED` delimiter added;
- MC2: the source URL carried in the block;
- MC3: the tool text also sent to the system prompt;
- MC4: the tool output not injected.

**Kept separate:**
- **URL provenance:** present only in the user sentence, absent from the block.
- **Fetched-content identity:** two URLs with identical bodies give identical blocks (#491).
- **Untrusted classification:** none.
- **Prompt placement:** the user role, inside the interior block.
- **Model uptake and behavioural consequences:** UNKNOWN.

No mitigation is proposed.

## 5. G-77 recheck (PR #496)

1. **The three consequences (TEST, CI):**
   - corroboration/promotion raises `AttributeError`, which is caught; nothing commits;
   - contradiction returns `False` with no demotion;
   - prose stats returns 0 and the corpus check is unanswered.
2. **Tier-8 interaction (SRC, independent):**
   - retire-then-contradict and `min(7, tier+2)` both date from `aa0e4d56` (23 Apr);
   - the docstring's "discard if already at Tier 7" is not implemented;
   - the interaction was live until #270 and has been masked since.
3. **Mutation evidence:**
   - 13 mutations on `b2be201a`: 11 caught;
   - M12/M13 (boot stops installing the wrapper) survived all 12 cases, so the file did not pin its own production premise;
   - a static boot-order pin (`821d0be5`) now catches both;
   - every wrapped arm has an independent killer besides the fix mutations.
4. **Adversarial experiments (EXP, candidate delegating `transaction()`):**
   - Writer parity 18/18;
   - atomicity suite 8/8 through the wrapper (5 of 8 fail today);
   - beliefs `INSERT` inside a callback bypasses tagging and the intake probe; traced production callbacks issue none;
   - nesting behaves identically, and tier-8 is not preserved.
5. **Documentation channel:**
   - #496's own INDEX/backlog hunk conflicted with #502; `8c026da4` removed it, and #496 now merges cleanly with #502;
   - #502 states "12-test exact-head run 46289206034" for `b2be201a`. The current #496 head `8c026da4` has 14 cases; its exact-head CI is pending.

**Wrapper-contract census (separate from G-77; SRC):**
- one production proxy class (`TaggingBeliefWriter`), installed at two boot sites;
- no `__getattr__` delegators;
- no consumer outside `substrate` reads Writer private attributes;
- `_inner` reach-through only in shutdown (`gui/server.py:806`, `run.py:132`);
- surface history: `write_many` (May) → `write_many_with_counts` (27 Nov) → `close`/`start` (28 Nov, #370) → `transaction` missing;
- `stage_warrant/recorder.py:69-79` claims the wrapper lacks `write_many`; that has been false since `da7ee763`.

## 6. Previously incorrect assumptions (corrected)

- **"The promised verb is a topic token":** false. Verbs are in `_STOP`; the topic is the nouns only. Caught by my own control.
- **"G-77 docs belong in #496":** superseded. #502 is the docs channel, and keeping both caused an INDEX conflict.
- **"The 11 tests exercise production wiring":** partially false at `2568ea82`. They mirrored the construction. The founder's factory test (`b2be201a`) and the boot pin (`821d0be5`) now exercise and pin it.
- **Junit capture:** exporting `PYTEST_ADDOPTS` across the mind-map step overwrote the XML. Run the two steps in separate environments.

## 7. Remaining UNKNOWNs

- the host revision, flags, live frequency and model uptake;
- the intended ToolCaller precedence contract;
- the intended meaning of "reflect on" for commitments;
- whether retired beliefs may be demoted;
- whether external tool text should be framed as interior;
- the canonical Sentence Code: NOT LOCATED.
