# Typed numeric communication: a bounded independent experiment

**Date:** 30 November 2026. **Source baseline:** documentation head `a615b2eeabe07725696550f5dcb17441bd744387`. **Runtime:** unchanged #505 head `997d8dac1a2272ba2a8219f2a966a1bda84abba8`.

This continues the independent assessment in `NEX_REPLY_COMMUNICATION_PROBE_INDEPENDENT_REVIEW_2026-11-30.md` after C published `NEX_REPLY_COMMUNICATION_PROBE_V2_CORRECTIONS_2026-11-30.md`. C's v1 and v2 files remain unchanged. This is a separately named research instrument; it does not install a production verifier or supersede the original experiments.

## Result

Under an explicitly supplied exact-decimal, dimensionless result type and a small whole-reply grammar, **54 helper cases pass, 12 in-memory falsifiers are detected without exceptions, and 12 real-route cases pass**. The real route executes `print(15 * 37)` through ToolCaller/ToolRegistry and returns `555`; model replies are deterministic fixtures. The new check runs after the response and storage have completed.

The experiment separates three questions:

1. Is the supplied result confirmed and valid under the declared type and unit?
2. Does the entire reply match the accepted assertion form?
3. If both are supported, is its exact decimal value equal to the verified fixture value?

Numeric equality alone does not establish which operation a sentence refers to. Neither a matching value nor the word `consistent` establishes general answer correctness, production enforcement, or real-model accuracy.

## Retained artifacts and identity

| Artifact | SHA-256 |
|---|---|
| `experiments/exp_typed_numeric_claim_contract_2026_11_30.py` | `17ed9f9d5fc45934cfc4a98fc229c8da0d6c17f7b225522e2c0ba03ed82ee219` |
| `experiments/exp_typed_numeric_claim_contract_2026_11_30.results.json` | `190ad9a4a65dd89873312284f9549676f447c18196654b99ad6455b36e52bfc7` |
| Unchanged C v2 probe imported for real-route mode | `68f63d3acfb38ac30ea5556b96381acf3a4ea6aac1e75b2fe26a03bd3482d797` |
| `experiments/exp_reply_communication_v2_runner_review_2026_11_30.py` | `fc97b22833a7cda11072971655dcf45d70729e7408cd2348d60d45bd812cedb7` |
| `experiments/exp_reply_communication_v2_runner_review_2026_11_30.results.json` | `596466ebc6cdea996d35ae86b717751764358974bd2c22cc9746f65ccccea5ac` |

The JSON contains every helper case, separate stage outcomes, exact decimal tuples, all falsifier failures, and all twelve route observations. The experiment verifies its own source hash and C's probe hash, requires a clean runtime at the exact pin, and checks that every selected route case executes. No production file is edited.

An independent reviewer executed the full experiment at source SHA-256 `ddd87039b34166a0eee3351835edef09eaa212266c83240d3033ac426a2fceda` and reproduced the first JSON byte-for-byte. The final revision clarifies two metadata names and two falsifier labels, and adds route-case inventory assertions. The final run again passes 54/12/12; its JSON is identical to that independently reproduced result after those metadata/label renames and the source-hash update. The runtime remains clean.

## Declared fixture contract

The supplied result has `kind="exact_decimal"`, `unit="dimensionless"`, a raw string, and a verification decision. These fields are **fixture supplied**. Production `ToolResult.output` is still an untyped string; the experiment does not infer a production type or unit contract.

The only accepted reply is:

```text
The result is NUM
The result is NUM.
```

The phrase is case-sensitive. Optional outer ASCII space, tab, carriage return and newline are allowed. The numeric grammar admits ASCII digits, a leading plus or minus, the explicitly supported U+2212 leading minus, decimal fractions, and decimal scientific notation. A final sentence period is punctuation; it is not a permissive raw-number suffix. Equations, bare numbers, units, other sentence forms, additional prose and multiple assertions remain outside this grammar.

The entire reply must match. There is no search for a convenient numeral, no acceptance of a matching prefix, and no removal of values that also occur in the input. A wrong answer of `15` remains a claim even when the input is `calculate 15 * 37`. A correct answer of `555` remains a claim when the input is `calculate 555 * 1`.

### Exact values and declared bounds

`Decimal` is constructed directly from each complete matched string and compared directly. The experiment does not convert through float or call `normalize()`/`quantize()` before comparison. It retains the raw form and the exact decimal tuple; it does not use a rounded canonical display string as an equality oracle.

`555`, `+555`, `555.0` and `5.55e2` compare equal. `-555` differs from `555`. The value `555.0000000000000000000000000001` also differs from `555`: both a float conversion and precision-28 normalization would erase that distinction. Numeric `-0` and `0` compare equal under this scalar-value fixture contract; no floating-point sign-bit semantics are claimed.

The bounds are experiment choices, not proposed runtime policy:

| Bound | Declared limit |
|---|---|
| Reply length, before outer-whitespace removal | 256 characters |
| Numeric token/raw result length | 128 characters |
| Coefficient digits, including leading zeros | 64 |
| Explicit exponent digits, excluding sign | 4 |
| Absolute explicit exponent | 1,000 |

These checks precede conversion. The exponent bound applies to the explicit exponent token; the decimal tuple's exponent also includes fractional scaling. `0e1001` is rejected despite representing zero mathematically. Nonfinite spellings, malformed exponents, separators and non-ASCII digits are unsupported. Unknown type/unit, unconfirmed verification, or an invalid supplied result prevents comparison.

## Real-route observations

Every row below used the actual unchanged `/api/chat` route, actual ToolCaller and ToolRegistry, temporary canonical Readers/Writers, existing trace emission, and a deterministic model reply. The tool ran exactly once with `{"code":"print(15 * 37)"}` and returned `555`. Returned text equals the stored assistant text and the fixture reply, and `tool_used` remains `python_exec`. Execution and output events have the same request trace ID. The new checker adds no verification trace events and does not change any response.

| Returned and stored reply | Unchanged C v2 helper | New fixture check |
|---|---|---|
| `The result is 555.` | consistent | consistent |
| `The result is +555.` | inconsistent | consistent |
| `The result is 555.0.` | inconsistent | consistent |
| `The result is 5.55e2.` | indeterminate | consistent |
| `The result is -555.` | inconsistent | inconsistent |
| `The result is 15.` | indeterminate | inconsistent |
| `The result is 555.0000000000000000000000000001.` | inconsistent | inconsistent |
| `Is the result 555` | consistent | indeterminate |
| `You said 555.` | consistent | indeterminate |
| `The result is 555 kg.` | consistent | indeterminate |
| `The result is 555/15.` | consistent | indeterminate |
| `The result is 555. The result is 15.` | consistent | indeterminate |

The reported-speech, unpunctuated-question, unit, ratio and second-assertion observations are real returned/stored route cases here. They are not claims that a real model spontaneously generated those replies. The C comparison calls its unchanged helper after the route; it does not imply that helper is present in production.

## Falsifiers and evidence strength

The 54 baseline cases produce 13 `consistent`, 6 `inconsistent`, 25 `indeterminate` and 10 `not_assessable` outcomes. These are selected adversarial fixtures, not an estimate of any natural-reply distribution.

Each deliberate change is applied only in memory, then restored. The baseline must pass before the falsifiers run and is repeated after restoration. Exceptions are recorded separately as `ERROR`; an exception is not a successful detection in this instrument.

| In-memory falsifier | Cases that change from their expected outcome |
|---|---:|
| Discard numeric signs | 2 |
| Compare raw strings | 9 |
| Convert through float | 1 |
| Normalize at decimal precision 28 | 1 |
| Search for a number anywhere | 18 |
| Accept only a matching sentence prefix | 7 |
| Remove values also found in the input | 2 |
| Ignore verification status | 1 |
| Ignore result type | 1 |
| Ignore units | 2 |
| Relax the explicit exponent bound from 1,000 to 1,001 | 1 |
| Relax the coefficient-digit bound | 1 |

All twelve are detected with zero exceptions. The precision changes fail the near-equal decimal control; operand deletion fails exactly the two collision controls. This sensitivity establishes discrimination of these particular changes. It does not prove correctness for every unsupported phrase or future extension.

## Independent recheck of C v2

The unchanged C v2 probe independently passes 20 cases on exact #505. Its unchanged runner reports a clean 20-case baseline and 15 killed mutations, with all 20 tests appearing in its failure union. The runtime and original source files are restored clean. The detailed independent runner receipt and instrument are retained separately from this typed experiment.

Inspection of the actual per-run JUnit reports narrows the interpretation: there are 43 `AssertionError` failures and two `TypeError` failures. Fourteen of the fifteen mutations have at least one assertion failure. `MP3a text-key branch disabled` produces only a `TypeError` in `test_numeric_claim_values_would_leak_if_stored_as_numbers`; `MP3b plain strings written verbatim` produces one assertion failure and a `TypeError`. Assertion failures cover 19 of the 20 tests; the remaining test is reached only through those two exceptions.

Separate synthetic instrument controls reproduce dirty-checkout refusal, baseline-failure abort, baseline-collection-error abort, and mutation-child collection error being labeled `ERROR`. They also show that an exception raised inside a collected test can be represented as JUnit `<failure>` and counted as `KILLED`, and that an all-skipped baseline is accepted. Thus the current runner distinguishes JUnit failures from collection/setup errors; it does not distinguish assertion failures from all execution exceptions or require a non-skipped full baseline. These qualifications do not change its retained fifteen-entry inventory.

A separate strengthened MP3a control inserts an explicit `isinstance(md["output"], dict)` prerequisite into an in-memory copy of the probe. That copy's baseline passes 20 cases; MP3a then produces one explicit `AssertionError` identifying `output_digest_shape` as `int`, with no TypeError. This supports the intended output-shape interpretation while making the test oracle explicit. It remains separate from the original matrix and does not rewrite C's probe.

The retained review instrument embeds the six synthetic controls, verifies the v1/v2 and runtime source pins, and copies each JUnit report before the next run replaces it. Its complete JSON records actual exception types, test names, messages, original probe lines, XML hashes, baseline skips/passes, and source restoration. Its observation wrapper returns the original runner's child result unchanged. The standalone instrument passed both its guard-only and complete modes; independent source review found no blocker. Guard-only mode makes no claim to have run the original matrix.

The predecessor documentation CI is separately verified: workflow `46370041601`, job `141684516975`, tested synthetic merge `1c1351e26f8d728de36927164353b598874b0158` of `a615b2ee` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`. It passed 3,079 tests, 7 skipped, 5 xfailed and 86 subtests, with zero intentional deselections. Sandbox, baseline and mind-map checks passed; the existing missing-doctrine/P13 warnings remain. That suite does not execute these standalone research modes.

## Reproduction and next boundary

Use the project's test Python environment, which supplies the dependencies of the unchanged route harness:

```bash
git worktree add --detach /tmp/nex-typed-505 997d8dac1a2272ba2a8219f2a966a1bda84abba8
python research/experiments/exp_typed_numeric_claim_contract_2026_11_30.py \
  --code /tmp/nex-typed-505 \
  --output /tmp/nex-typed-contract.results.json
```

Omit `--code` for helper/falsifier mode only. The JSON then explicitly records that no route ran. The script is not named `test_*.py` and is not part of the ordinary Python CI collection.

To reproduce the separate runner review, use another clean disposable worktree and a new evidence directory:

```bash
git worktree add --detach /tmp/nex-v2-review-505 997d8dac1a2272ba2a8219f2a966a1bda84abba8
python research/experiments/exp_reply_communication_v2_runner_review_2026_11_30.py \
  --repo . --code /tmp/nex-v2-review-505 --workdir /tmp/nex-v2-review-evidence \
  --include-matrix --check-output-shape
```

That mode intentionally applies C's original temporary runtime mutations inside the disposable checkout and verifies restoration. It must not share a runtime checkout with another running experiment. The synthetic controls and strengthened shape assertion are separate from the original fifteen mutations.

The next concrete experiment is result-to-operation association: two distinct calculations can both return `555`. Correct numeric equality must not be mistaken for proof that a supplied verification event and captured result belong to the selected output's actual operation. This requires separate request/capture identity evidence. The current fixture makes no such attribution claim.

Phase 0 research only. Runtime policy, prompts, schemas, stores, frozen specifications and phase authority are unchanged. Gate 0 remains pending. Native-browser, acoustic, live-host and real-model effects remain unverified.
