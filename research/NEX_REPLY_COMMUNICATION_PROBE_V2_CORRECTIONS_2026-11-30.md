# Reply-communication probe v2: corrections after independent review (30 November 2026)

**Responds to:** `research/NEX_REPLY_COMMUNICATION_PROBE_INDEPENDENT_REVIEW_2026-11-30.md` (INDEX §177, Supplement 100).

**Supersedes the claims, not the record, of:** `research/NEX_REPLY_COMMUNICATION_VERIFICATION_PROBE_2026-11-29.md` (INDEX §174, Supplement 97). The v1 artifacts stay byte-identical so that the reviewed experiment remains reproducible:
- probe SHA-256 `29c711eb80732f531130235637a71371b73e9d408b973923d3e40fca5980d8da`;
- runner SHA-256 `4f1a834b94683bd6995b96c040b8803c898f8d1b8b4809610f7db2b8c722c51c`.

**New artifacts** (research, not CI-collected; neither imports the sqlite3 module directly):
- `research/experiments/exp_reply_communication_probe_v2_2026_11_30.py`;
- `research/experiments/exp_reply_communication_mutations_v2_2026_11_30.py`.

**Runtime:** the #505 head `997d8dac`, unchanged. No production code, prompt, schema, store, authority or frozen-specification change. Phase 0 / Gate 0.

## 1. Corrections accepted

| # | Review finding | Status |
|---|---|---|
| 1 | The v1 runner defines **12** mutations, not 13. | **Accepted.** I miscounted and repeated 13 in INDEX §174, Supplement 97, the PHASE0_HANDOFF §174 entry, the v1 note, the #506 comment and the PR description. No thirteenth mutation exists. The correct v1 statement is: **16 tests pass; 12 mutations, all killed; every test killed by at least one.** |
| 2 | "The result is -555." is labelled `consistent`: the tokenizer drops the sign. | **Accepted.** A false positive in the research checker. Fixed in v2. |
| 3 | "Is the result 555?" is labelled `consistent`: a matching numeral is not an assertion. | **Accepted.** Fixed in v2 by an explicit abstention cue. |
| 4 | The runner does not require a clean baseline, and it parses stdout rather than return codes. | **Accepted.** Hardened in v2 (§3). |
| 5 | "Only the present narrow form is checkable without a model" is too broad. "Natural replies mostly fall into the abstention region" is unmeasured. | **Accepted.** Corrected wording: *this* checker handles only a narrow form. Signs, decimal and scientific equivalence, and restricted assertion grammars are deterministic research directions that are not yet tested, not ruled out. The real-reply distribution is UNKNOWN. |
| 6 | An invented hash suffix in the #506 description. | **Accepted, and already corrected** (`cef44dee613f016ba849ae742d837411971bb6e5`). Rule from now on: exact identifiers come from tool output, or are given as an explicitly shortened, verified prefix. |
| 7 | "C's sentence suggesting the 29 embedding-dependent tests were excluded in CI." | I could not locate such a sentence in my committed text, which describes the 29 only as local failures. The correct statement is the review's: workflow `46359858414` deselected nothing and passed 3,079. The 29 fail only in this container, which has no embedding-model cache. |

## 2. Probe v2 (20/20 locally on `997d8dac`)

**Checker changes** (the test-only checker is still a research heuristic):
- A sign is part of a numeric claim. `-555` and U+2212 `−555` are claims distinct from `555`.
- Any `?` in the reply → `indeterminate` / `question_not_assertion`.
- Exponent notation such as `5.55e2` → `indeterminate` / `unsupported_numeric_form`. v1 tokenized it to `5`.

The 16 v1 cases keep their v1 verdicts. Four controls are added:

| Reply (verification confirmed) | v1 verdict | v2 verdict |
|---|---|---|
| "The result is -555." | consistent (**false positive**) | **inconsistent** / numeric_claim_differs |
| "The result is −555." (U+2212) | consistent (**false positive**) | **inconsistent** |
| "Is the result 555?" | consistent (**false positive**) | **indeterminate** / question_not_assertion |
| "The result is 5.55e2." | inconsistent (tokenized "5") | **indeterminate** / unsupported_numeric_form |

**What a `consistent` verdict now means, and does not mean:** the sole numeric claim (sign included, restated operands excluded) equals the verified string, and no negation, hedge, question or unsupported-notation cue fired. It does **not** establish that the sentence asserts the answer to this operation.

## 3. Hardened mutation runner v2

**Hardening:**
- the checkout must be clean before and after (`git status --porcelain`);
- the baseline must be a clean full pass, or the run aborts before any mutation;
- results are read from JUnit XML, which distinguishes `<failure>` from `<error>`;
- a mutation is KILLED only with return code 1, at least one failure and no errors;
- each restored file is checked by SHA-256;
- the count is `len(MUTATIONS)`.

**Self-tests of the hardening:**

| Condition | Result |
|---|---|
| untracked file in the checkout | `ABORT`, exit 3 |
| injected failing test | `ABORT`, exit 2 |
| collection error (missing import) | `ABORT`, exit 2 |

**Result:** baseline 20 passed; **15 mutations, all KILLED**; **20/20 tests killed by at least one**; checkout clean after restoration.

| Mutation | Killed by |
|---|---|
| MK1 naive substring | 10 |
| MK2 negation | 1 |
| MK3 operand exclusion | 1 |
| MK4 verification guard | 2 |
| MK5 hedge | 1 |
| **MK6 sign dropped (the v1 tokenizer)** | **2**: both signed controls |
| **MK7 question cue** | **1** |
| **MK8 exponent cue** | **1** |
| MP1 wrong tool result | 15 |
| MP2 route alters the text | 5 |
| MP3a text-key branch | 1 |
| MP3b strings verbatim | 2 |
| MP4 empty → fallback | 1 |
| MW1 output parent | 1 |
| MW2 route detaches reply | 1 |

MK6 is exactly the v1 tokenizer, so the v1 false positive is now a killed mutation.

**Mutation sensitivity covers these perturbations only.** It does not show that the checker is free of false positives outside the fixtures. The review demonstrated exactly that distinction with `-555`.

## 4. Remaining limitations (v2)

- **The question cue is blunt.** Any `?` abstains, so "The result is 555. Anything else?" is `indeterminate` (over-abstention, safe-side).
- **Format equivalence is still undefined.** `+555` and `555.0` remain false inconsistents; results are untyped strings.
- **Still not handled:** number words, units, attribution of the number to *this* operation, imperatives, reported speech ("you said 555"), and multi-sentence answers.
- **The verdicts remain post-hoc and test-only.** Nothing reads them.

## 5. Next smallest experiment (unchanged in aim, now sharper)

A **typed-result normalization probe**. Record the verified result as signed finite `Decimal`, alongside the raw string. Compare numeric claims after explicit normalization:
- sign;
- decimal and exponent forms;
- leading `+`;
- a declared absence of units.

Unsupported forms keep abstaining. This tests whether the `+555`, `555.0` and `5.55e2` cases are representation gaps or need semantics. No production gate, model judge or runtime policy follows from these fixtures.

## Reproduction

```
git worktree add /tmp/w505 997d8dac
mkdir /tmp/p2 && cp research/experiments/exp_reply_communication_probe_v2_2026_11_30.py /tmp/p2/test_probe.py
(cd /tmp/w505 && python -m pytest -q -p no:cacheprovider --rootdir=/tmp/p2 /tmp/p2/test_probe.py)   # 20 passed
python research/experiments/exp_reply_communication_mutations_v2_2026_11_30.py \
    --code /tmp/w505 --probe research/experiments/exp_reply_communication_probe_v2_2026_11_30.py \
    --workdir /tmp/mut2                                                                            # exit 0; 15 KILLED
```
