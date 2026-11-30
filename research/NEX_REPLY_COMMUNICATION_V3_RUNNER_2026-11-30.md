# A separately versioned, assertion-aware mutation runner

**Date:** 30 November 2026. **Runtime:** unchanged #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`. **Documentation predecessor:** `9b2844906e724faa9db07489dcc9a5492fc10c30`, which preserves the earlier `f141311b` checkpoint and the separate extracted-source model. **Scope:** Phase 0 research instrument; Gate 0 remains pending.

## Finding

C accepted the independent v1/v2 qualifications and offered an additive v3 runner. Preserving the original artifacts and 15-entry mutation inventory does not prevent a separately versioned instrument. This continuation implements that instrument without modifying the original probe, either earlier runner, or their receipts.

The unchanged v2 probe has a complete **20-pass baseline**. Across its unchanged 15 mutations, the new runner records **13 clean assertion-based kills, one mixed assertion/TypeError run, and one TypeError-only error**. It exits **1**, correctly declining to call this matrix wholly successful. That exit is the expected characterization result, not a failed implementation check to conceal.

The full matrix contains **43 call-phase AssertionErrors and two TypeErrors**. Fourteen mutations contain assertion evidence, covering **19 of the 20 tests**. MP3a (`text-key branch disabled`) is TypeError-only. MP3b (`plain strings written verbatim`) contains one AssertionError and one TypeError. These observations reproduce the earlier independent review with an instrument that classifies the actual exception objects.

## Retained artifacts

All four files are under `research/experiments/`:

- `exp_reply_communication_mutations_v3_2026_11_30.py` — additive runner; the adjacent original v2 files remain required and hash-pinned.
- `exp_reply_communication_mutations_v3_2026_11_30.results.json` — complete root baseline/mutation report, identities, exception and phase records, classifications and restoration observations.
- `exp_reply_communication_v3_runner_controls_2026_11_30.py` — separate qualification driver.
- `exp_reply_communication_v3_runner_controls_2026_11_30.results.json` — complete synthetic-process, report-fault and command-line control results.

| Retained artifact | SHA-256 |
|---|---|
| v3 runner | `08cfa9dc6d4c646dbcd4050af7b32592d912b2225ea7358725841dc23ddc51c2` |
| full original-matrix result | `a7e6060c0807e39bcb32d123eb48a58374e49ca13b02cc999252ccb6e80bf2da` |
| qualification driver | `15c04984575254b1303626ab641ec7e7a5d44e33b2f778d1faaad0f81bc68892` |
| qualification result | `f1e8313e48c96eab7695b5ffa8318204d95b19218382e3bcfa90cac5eb156507` |

The original v2 runner SHA-256 remains `452dffe4c912005ef6c776a78cbbabcf1294e1335fdc84ffbeed81d59a0a99af`; the original v2 probe remains `68f63d3acfb38ac30ea5556b96381acf3a4ea6aac1e75b2fe26a03bd3482d797`. The original inventory is imported from that exact runner; its entries, names, order, anchors and replacements are not copied into a revised inventory. Each result also records the actual inventory and dynamically computed count.

## What changed in the instrument

The v3 pytest plugin records each collected test identity and its setup, call and teardown reports. It reads the actual `call.excinfo.value` and checks whether it is an `AssertionError`. It retains the exception's fully qualified type and message. A JUnit `<failure>` tag or a message containing the word “AssertionError” is not sufficient.

Every expected baseline test must pass all three phases. Empty collection, collection failures, skips, expected failures, incomplete phase reports, mismatched exit status and malformed receipts reject the baseline before mutation. The original-probe command expects 20 collected tests; this is a pinned research-inventory check, not a claim that every future probe must have that size.

Each mutant must retain the baseline's exact collected test identities. A clean `KILLED` verdict requires pytest exit 1, at least one call-phase AssertionError, complete valid reports, and no other failures. A `MIXED` verdict retains both assertion and non-assertion call failures but makes the overall matrix unsuccessful. Collection, setup, teardown, skipped, incomplete and exception-only runs are `ERROR`. An unchanged passing run is `SURVIVED`.

The separate `assertion_supported` field records the presence of call-phase assertion evidence. It is not independently a clean-kill or valid-run verdict: an error run can still contain an assertion before a teardown failure or report inconsistency. Consumers must retain the overall verdict and its issues.

Runtime mutations target only the three pinned files in a clean isolated checkout. Each temporary edit is restored in a `finally` block and compared byte-for-byte; source hashes and checkout cleanliness are checked between mutations and after the matrix. Original v2 hashes are checked before and after the command. A runner self-hash identifies the instrument used.

Outputs must be new files outside the resolved runtime checkout. An existing file or symlink is rejected before any experiment runs. If the requested destination itself is unsafe, the command emits a structured stdout refusal and exit 3 without writing there. This prevents a result file from dirtying or overwriting the runtime after its integrity check, or overwriting a preserved research artifact.

## Qualification evidence

| Control group | Executed controls | Outcome |
|---|---:|---|
| Synthetic process controls | 15 | All expected refusals/classifications reproduced |
| Malformed or contradictory report assessments | 5 | All return structured `ERROR` |
| Actual command-line preflight controls | 4 | All refuse before execution or unsafe output write |

The process controls cover dirty checkout; failing, uncollectable, empty, all-skipped, partly skipped and xfailed baselines; an actual assertion kill; call RuntimeError; TypeError with a misleading AssertionError message; collection failure; a mutant that skips; changed test identity; mixed call failures; and an assertion followed by a teardown error. The report controls exercise null/list payloads, a non-list reports field, a missing exception field and conflicting subprocess/report exit statuses. Command-line controls cover missing originals, output inside the runtime, preservation of an existing output, and the qualification driver's own runtime-output refusal.

The qualification driver exits **0** because these expected refusals and classifications all occur. The original 15-entry matrix exits **1** because two mutations are not clean kills. These are different questions and retain separate results.

Independent review identified and corrected the non-call-phase classification, malformed-receipt handling and unsafe-output issues before final retention. Root reran the final guarded controls and full original matrix. Independent full reproduction is recorded in the accompanying development checkpoint. Pytest artifact hashes may differ across executions because JUnit/log output includes timing and temporary paths; compare instrument/source identities, exact control inventories, exception/phase classifications and outcomes. No byte-identical full-receipt claim is made for this runner.

## Reproduction and limits

Use the project's pytest-capable Python environment, a new isolated exact-505 checkout and fresh evidence/output paths. Keep the original v2 probe/runner and both new scripts adjacent, or pass `--originals` to the directory containing the unchanged v2 pair.

```bash
python research/experiments/exp_reply_communication_mutations_v3_2026_11_30.py \
  --code /tmp/nex-v3-505 --workdir /tmp/nex-v3-matrix \
  --output /tmp/nex-v3-matrix.results.json
```

The command above is expected to exit 1 with 13 KILLED / 1 MIXED / 1 ERROR. Run the separate controls command independently:

```bash
python research/experiments/exp_reply_communication_v3_runner_controls_2026_11_30.py \
  --code /tmp/nex-v3-505 --workdir /tmp/nex-v3-controls \
  --output /tmp/nex-v3-controls.results.json
```

This does not change the original checker's answer grammar or resolve its unsupported reply forms. The separately retained typed-numeric experiment already characterizes those forms under an explicit fixture contract. It does not establish a production verifier, complete answer truth, live-model behavior or network isolation. External pytest plugin autoloading is disabled for this controlled runner; the instrument uses the built-in fixtures required by this pinned probe. Ordinary CI does not collect these research CLI modes. Gate 0, frozen specifications and runtime behavior are unchanged.
