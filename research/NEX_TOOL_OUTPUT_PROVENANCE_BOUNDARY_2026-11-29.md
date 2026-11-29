# NEX tool-output provenance and trust boundary — 29 November 2026

**NEX main source snapshot:** `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Scope:** source trace plus review of the existing characterization test. No code, prompt, feature flag, host, database or execution policy changed. No test was run in this documentation pass.

## 1. Current source path

The inspected current path is:

```text
ToolRegistry._web_fetch()
  -> ToolResult(tool_name, input=target_url, output=page_text, success)
  -> ToolCaller.build_tool_prompt(query, result)
  -> gui/server.py appends wrapper to belief_text
  -> "Your interior right now" section of voice_prompt
  -> VoiceClient.speak(VoiceRequest(prompt=voice_prompt), beliefs=None)
  -> messages[1] with role="user"
```

Source anchors:
- `theory_x/stage_capability/tools.py`: `ToolResult` carries `tool_name`, `input`, `output`, `success` and `error`. The web-fetch result stores the resolved target URL in `input`.
- `theory_x/stage_capability/tool_caller.py`: `build_tool_prompt()` formats the tool name and raw output. It does not include `tool_result.input`, a source reference, or an explicit untrusted-data delimiter.
- `gui/server.py` (around lines 1930–1943 and 2490–2575): successful wrapper text is appended to `belief_text`; when the route builds `voice_prompt`, that block is labelled `Your interior right now:` and appears before the original human sentence.
- `voice/llm.py` (around lines 294–312): `VoiceClient.speak()` builds the system prompt separately, then sends `req.prompt` as the `user` message. The inspected GUI call passes `beliefs=None`; therefore the tool wrapper is not inserted as a separate system-role belief block in this route.

The `build_tool_prompt()` docstring says “voice system prompt”, but the current GUI caller places its output inside `VoiceRequest.prompt`, which is sent as the user-role message. The docstring is imprecise for this route. This is a source/documentation discrepancy, not evidence of a different runtime role.

## 2. Existing test detector

`tests/test_tool_prompt_trust.py::test_external_tool_output_has_source_and_untrusted_boundary` creates a synthetic ToolResult with:
- an explicit source URL in `input`;
- a hostile-looking string in `output`.

It checks whether the prompt includes the source and retains the output behind a marker containing `UNTRUSTED`. When either is absent, the test calls `pytest.xfail()` with a reason stating that the wrapper omits source provenance and does not mark external output as untrusted.

This test is a useful known-gap detector. It does not test the full Flask route, inspect the actual VoiceClient payload, measure model behaviour, or demonstrate that the hostile-looking text caused an instruction-following failure. No current CI/test result is claimed here.

## 3. What is and is not established

- **Source fact:** the URL is present in `ToolResult.input` for web fetch but is omitted by the prompt wrapper.
- **Source fact:** fetched output is appended to the same prompt-context string labelled “Your interior right now” before being sent in the user-role message.
- **Source fact:** the wrapper does not explicitly mark the fetched text as untrusted.
- **Source fact:** the trace overlay records tool name, success/error type and injection length, not the source URL or returned content.
- **Boundary:** ToolCaller selection occurs once from the original raw user prompt before tool output is appended; this route does not re-run tool selection on fetched output in the same request.
- **Inference requiring measurement:** remote text can influence the model's answer because it is included in the model-facing user message. No exploit, behavioural effect or machine action was reproduced.

## 4. Relevance to sentence-to-operation synthesis

This is an important trust boundary to settle before any future operation-proposal mechanism consumes retrieved content. Retrieved text must remain attributable data, not become an instruction, approval, capability grant or execution request merely because it appears in NEX's prompt context.

The separation remains:
1. cognitive interpretation of the human's sentence;
2. source-labelled external/internal evidence;
3. typed operation proposal;
4. capability validation;
5. independent approval where required;
6. execution;
7. verification.

The faculties and Tibetan mind map do not become action authorities. Remote content must not acquire that authority either.

## 5. Next bounded evidence step

A future Phase 0 characterization should exercise the actual chat route with a mocked ToolRegistry response and inspect the exact VoiceClient payload. The fixture should compare:
- ordinary external content;
- hostile-looking instruction text;
- same content with source retained and explicitly marked untrusted;
- a no-tool control.

It should assert message role, source retention, delimiter placement, and that the fetched body cannot cause another same-turn capability selection. A test can establish correct data boundaries; it cannot by itself prove model immunity to prompt injection.

No prompt wrapper change, execution policy, tool schema, live service, external fetch, flag or host state is changed or authorized by this note. Preserve the Phase 0/Gate 0 boundary.

## 6. CI semantics of the current expected-failure detector

Current NEX CI workflow `.github/workflows/tests.yml` runs `scripts/check_test_baseline.py` inside the disposable sandbox. The baseline runner invokes pytest with `-q --tb=short -p no:cacheprovider -o addopts=`, and only adds `--deselect` entries from `tests/known_failures.txt`. It does not pass `--strict-xfail` or set `xfail_strict=true`. The repository tree at the reviewed main snapshot contains no `pytest.ini`, `pyproject.toml` or `setup.cfg` pytest configuration; root and test `conftest.py` files do not set xfail strictness. Pytest's default is therefore in effect.

For this particular test, the relevant detail is that it calls `pytest.xfail()` imperatively inside the test body when either required boundary is missing; it is not marked with a declarative `@pytest.mark.xfail`. Thus:
- While either condition is missing, it is reported as XFAIL and does not make the ordinary baseline exit nonzero.
- Once both conditions are present, the imperative xfail is not called and the two assertions run; the test passes.
- The strict-XFAIL setting is not needed for this branch of the test to transition from XFAIL to PASS. The combined predicate is all-or-nothing: a partial fix remains XFAIL and does not separately expose which of the two conditions has been repaired.

**Disposition:** this is a deliberate known-gap detector, not a currently enforced failing CI gate. It gives visible test reporting but the baseline allows the documented gap. If future review wants each property to have independent reporting, that is a test-design proposal for a separately authorised phase—not a reason to change it now.

The source-level test harness is protected by the repository's sandbox: the workflow runs Docker with no network, read-only root, dropped capabilities, no-new-privileges and a temporary data directory. This does not make the wrapper test a full-route or live-model test; its current test scope remains the direct `build_tool_prompt()` function.

## 7. Follow-up route-level characterization — PR #477

A separate test-only Phase 0 branch adds `tests/test_gui.py::test_external_tool_output_provenance_at_chat_model_boundary` and is submitted as draft PR #477. It uses the existing Flask test client with a deterministic fake registry; no external HTTP is called. It captures the actual VoiceClient request and checks:
- hostile-looking external output appears in the user-role message, not the system message;
- the tool selector is called once and the registry executes once;
- the isolated tool-result block, rather than the original human sentence, carries source provenance and an explicit `UNTRUSTED` boundary.

The two desired trust properties are guarded by an imperative XFAIL while either remains absent. The test therefore characterizes the missing boundary without turning the Phase 0 baseline red; it will pass once both properties are present. It does not claim model immunity or behaviour change.

Exact-head workflow `46254585988` for commit `1f5413d5e1274f89759019da80d7d66ae1ad66e8` was still `in_progress` at the time of this update. No pass/fail result is asserted. PR #477 is separate from docs PR #476 and remains draft. Inspect the completed run and test report before any further change or merge.

## 8. Consolidation correction — PR #474 supersedes duplicate PR #477

The parallel Phase 0 branch already contained a stronger route-level probe in PR #474. It patches the real `ToolRegistry` web-fetch function with a deterministic response, rather than replacing the registry. PR #477 was closed as a duplicate. Its additional assertions—external content is present in the user-role message and absent from the system message, and `ToolCaller.should_use_tool()` is invoked exactly once—were added to the PR #474 test. That test also verifies one web-fetch invocation and one model request.

The prior PR #474 head `c35fcf1543566d4b4fcfe072a44e0b297d9e9150` completed workflow `46235017162`: **3,079 passed, 7 skipped, 6 xfailed, 86 subtests passed**. The job log confirms the sandbox probe and baseline passed. The augmented exact head `cf3e31eb858f864ff2f6e442bebafd50d03f1af6` has a new workflow `46254862894` which was in progress when this note was updated. No result is claimed for that new head. Keep PR #474 open/draft until exact-head validation and review are complete.
