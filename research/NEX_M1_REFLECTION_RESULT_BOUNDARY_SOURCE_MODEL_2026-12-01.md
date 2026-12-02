# Phase 0 — M1 reflection result and persistence boundary (1 December 2026)

Exact runtime source #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8; #506 parent 4f024ae3114ba9b5ea1896b6594ed055adb4b8c6. Separate offline selected-source lane. No numbered section, live invocation, scheduling, chat integration, production/schema/flag change or Gate 0 advancement.

## A/B — prediction from earlier evidence

The prior M1 verifier follow-through (research/NEX_M1_VERIFIER_OBSERVATION_PROVENANCE_FOLLOWTHROUGH_2026-12-01.md) established that a selected near-antipodal row (.9990000128746033, actual "marker") and absent-actual score1 fallback can produce equal captured request arguments. Reuse complete previous receipt SHA256 416e52a9bfb5f8532b572e6d45641da48d500229fc3072607d71e42587a00c60, replay that near-antipodal row verbatim, do not repeat producer execution. Earlier G60 detector/write refusal separated detection from persistence; M1 has no cooldown/dedup (existing test_metacog_digest.py explicitly tests repeated writes). Predict that successful capture can precede a failed summary write, and explicit rerun generates another request if evidence remains eligible, not recovery of previous text. Then ask whether a committed summary implies a conforming three-line reflection.

Source: tools/metacog_digest.py blob e94f1eeddf3c82da3f1b74af21200a9f6883edf6 lines67–153 collect, format, speak, response.text.strip(), unconditional INSERT, return. No exception catch, summary read, retry journal or line-count validation in this path. substrate/writer.py blob 788e7da09d3790a56317afa1f9a084a0e0d080fc source: write waits on Future, commits before returning lastrowid, errors propagate; canonical Writer not executed here. Prior M1 tests cover flag, window, threshold, successful store and repeated writes; these specific controls are distinct.

## C — result and recovery fixture

Four cohorts, two invocations each, two executions. Exact selected M1 functions; replayed historical verifier fixture row into disposable SQLite with exact relevant DDL; synchronous IO, fixed clock, local flag, synthetic request/register and capture-only numbered response. Capture arguments checked equal to prior captured request. One precise pre-SQL summary refusal or one capture exception, restored on explicit next call. Signature is capture attempts / capture returns / summary attempts / successful adapter commits / cumulative summary rows.

| Cohort | First call | Explicit next call |
|---|---|---|
| Healthy | 1/1/1/1/1 | 1/1/1/1/2 |
| Pre-SQL summary refusal | 1/1/1/0/0 | 1/1/1/1/1 |
| Capture refusal | 1/0/0/0/0 | 1/1/1/1/1 |
| Summary refusal then exact lower-window boundary | 1/1/1/0/0 | 0/0/0/0/0 |

First faults escape original run_once, caught by instrument. Explicit in-window retries store response 2, not response 1. Boundary case returns None with unchanged source event, no request. Healthy repeat control credits existing test. No autonomous retry or real transport failure measured. Complete 28,447-byte receipts identical SHA256 4b80673409f5a0e030def503ae745cb64a0ba02ef937be0eab40d6fd852c06e4.

## C follow-through — selected original Voice response handling

Same prior row and identical captured payload across six cases. Original selected VoiceClient.speak and regex/strip from voice/llm.py blob a41e04db8569393dc2ae2ebe622cf1e67ae3de66, lines149–209 length2138/FNV f5f25b53, lines292–322 length1351/FNV 9fc79613 (without final newline). Same original M1 functions. Synthetic construction, request/response classes, system-builder stub, model/url, prescribed dict transport, temperature .7, local flag/clock and partial SQLite adapters. No actual full VoiceClient construction, complete system prompt or model call.

| Raw response content | Deflection fallback | Summary rows | Stored text |
|---|---|---:|---|
| A / B / C on three lines | false | 1 | original three lines |
| A | false | 1 | A |
| Empty string | false | 1 | empty string |
| Whitespace | true | 1 | empty string |
| JSON null | false | 0 | AttributeError at original M1 .strip() |
| As NEX | true | 1 | As NEX |

Every stored case returns peak_count1. Complete response and fallback metadata captured separately; summary schema stores neither. Complete 23,420-byte receipts identical SHA256 a0c9cde4e0c18c8f66047227b43a01924459a013e275a227c68ef8ffc1ca870e. Source rows unchanged across both studies. Both existing-output refusals exit1, preserve digests. Python3.13.5 SQLite3.46.1 UTC. Same-environment repetition, not independent reproduction. No real model distribution, host or full runtime claim.

## D/E — interpretation, reopen and next action

Peak_count measures selected rows; summary count measures commits, neither establishes a conforming reflection. An available capture result can be lost at a refused write. Explicit re-entry is a new capture, or nothing if evidence expired. Blank/single-line/fallback summary can persist without its Voice diagnostic flag. Preserving imperfect generated text could be intended; no defect classification or repair selected. Reopen on changed contract, source or canonical counterexample. Next smallest canonical check: original manual-only M1 with canonical Reader/Writer and actual VoiceClient request_fn capture, same producer row, blank/null/three-line controls and one precisely scoped pre-SQL summary refusal. No live CLI invocation; only contained fake transport. No established reader of persisted summary rows beyond inspected tool scope; no downstream cognitive effect claim. Canonical Work checkout/venvs unavailable, Flask missing, direct Git DNS fails. Do not repeat successful G60 canonical cooldown or expiry dual-input controls already recorded in ledger.

Docs-owner additive wording: At exact #505, M1 selected-source result controls separate successful capture from summary persistence. Explicit rerun reissues request while peak remains in-window; exact lower-boundary rerun returns None. Selected original VoiceClient.speak/strip + M1 accepts empty/single-line/fallback text with peak_count1, whereas null fails before INSERT. Scripted offline response/adapter controls, not full canonical application or model/host evidence, no approved policy/repair. M1 remains manual-only. Five standard docs deliberately unchanged pending existing owner patches; §202 reserved. Integrate additively after owner reconciliation.

Complete local evidence packet nex-m1-result-boundary-evidence-20261201.tar.xz 14008 bytes, SHA256 aa91606fa4a04286e14a37e6a32d6ccf9ce815bfa84e2c182514beac535e44ad, Git object identity 9d51de5bdd40cf925aed5b765b0ef2369cb5477a. Attached separately, not represented as uploaded to Git. Includes both complete paired receipts, both drivers, original extracts, earlier paired receipts, relevant DDL, refusals, manifest and full local report. Replay with TZ=UTC python result_boundary.py NEW.json or TZ=UTC python voice_result.py NEW.json; never overwrite a receipt.

Previous exact #506 CI46565965399/job142364952509 completed on synthetic merge 712f4b1875db6a3d0200a4ea2614673145cd5c21 into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed, 7 skipped, 5 xfailed, 86 subtests, 208.24s, zero intentional deselections, baseline OK. Completed job log separately read; not evidence of these fixtures.
