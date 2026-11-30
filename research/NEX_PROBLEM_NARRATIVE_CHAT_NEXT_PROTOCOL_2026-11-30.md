# Problem producer → parallel chat contexts: proposed bounded observation

**Status:** source and scope review only; no fixture or new runtime observation has executed.

**Runtime anchor:** `997d8dac1a2272ba2a8219f2a966a1bda84abba8` (#505).

**Documentation anchor:** `f1352fafa2e020774cf1cf8943d7c71b7afd46ea` (#506, §197).

**Owner:** `/root/two_status_review` prepares this protocol; root owns assignment and publication. No section number is reserved. G-51 and the separately marked G-59 audit remain distinct work.

## Decision value and prior evidence

The useful question is whether one real `ProblemMemory.open()` result feeds two different actual chat-context consumers differently when the same stored problem is requested by its exact title and by a natural prefixed request. The proposed observation follows the original producer, its original narrative hook, both current consumers, actual Flask prompt assembly, and the original VoiceClient payload builder. The independent retrieval paths matter: a missing narrative sentence would not establish that the problem disappeared from the model input.

This is not the first narrative-filter or route-delivery study. The inspected prior work already establishes adjacent boundaries:

| Evidence inspected | Existing boundary | Remaining distinction here |
|---|---|---|
| `tests/test_self_narrative.py` at #505 | Actual canonical writes, direct matching/nonmatching formatter calls, five-row cap, and a real ProblemMemory `problem_opened` hook | The hook test stops at the stored row; the formatter tests use separately supplied narrative text and context objects |
| `tests/test_problem_memory.py` at #505 | Actual open/resume, content-word matching including natural queries and punctuation, and direct problem formatting | No narrative plus actual HTTP/model-payload comparison |
| PR #450, head `b33022cfaf47cc34dc8eec316cd583c15e6d880e` | A seeded groove alert reaches real Metacognition and SelfNarrative, then an actual Philosophical `/api/chat` request and the VoiceClient user-message payload; a separate Technical request stops at the gap gate | Already proves positive narrative route delivery, but uses a different producer and does not compare the same problem's parallel consumers across exact/prefixed requests |
| PR #493, head `da9b8417cf8c4d36ebb0dd0f9ad588f808fc204b` | Actual repeated Metacognition ticks and persisted narrative source IDs; direct route-equivalent positive/negative topic-filter calls | Explicitly omits the full HTTP route and model boundary; its negative query concerns an unrelated topic |
| PR #452, head `e3e1e037f0769e66e62b84fe982abf37f49e1485` | Rut-mirror production/flag/throttle behavior and direct literal-topic formatter controls | No ProblemMemory producer or actual chat-payload comparison |
| PR #449, head `8132db2a338727e580e3269ad148277db727b0d4` | A real repeated groove consumer feeds both generic Metacognition and topic-filtered SelfNarrative formatters | Already establishes two parallel reflective projections; no ProblemMemory producer or actual Flask request |
| PR #497, head `961f317201396716a491984605e1669f6aefaf36` | A real FocusLoop observation reaches ProblemMemory formatting, the Flask gap gate and VoiceClient transport | Directly seeds its problem row and constructs ProblemMemory without SelfNarrative; measures marker-based gate counting rather than the joined narrative path |
| Current G-51 study | Real ProblemMemory opens, tags and narrative hooks preceding actual Counterfactual selection | No chat or VoiceClient request; preserve its ownership and evidence |

The five PRs above are draft/open/unmerged in the retrieved metadata. Their inspected patches are prior evidence even though they are absent from the #505 test tree. Search coverage includes the pinned runtime tests, #506 research and navigation documents, bounded GitHub title/body queries, and the full relevant PR patches. This is not an exhaustive statement about private workers or every historical branch.

Prior-test review status: these are the boundaries covered by the inspected test assertions and saved research descriptions. This source review does not rerun their tests, experiments or historical CI, and makes no fresh pass claim for them.

## Source chain and ownership

1. `run.py` constructs one Stage-SelfNarrative instance with the shared conversations Writer/Reader, passes that same object into ProblemMemory, and attaches both objects to AppState before `create_app`. This is the relevant owner relationship to reproduce. The separate `gui.server.create_default_state(with_tools=True)` constructs ProblemMemory without SelfNarrative and leaves the optional AppState narrative field unset. A fixture that relies only on that alternate constructor would silently omit the producer hook.
2. Original `ProblemMemory.open(title, description)` generates tags, writes an `open_problems` row and then calls the configured narrative with `Beginning to track open problem: '{title}'`, trigger `problem_opened`, and the returned problem ID. Original `SelfNarrative.write_narrative()` writes the actual narrative row and its own real timestamp. Neither constructor itself opens another database or starts a faculty thread; the canonical Writers do own real worker threads.
3. `/api/chat` strips the input prompt. It first calls the real `ProblemMemory.find_matching(prompt)` and formats the first match. The matcher compares cleaned title/description words with the query and requires at least two shared tokens. The resulting `Open problem`, description and plan block is appended to `belief_text`.
4. Later in that same request, the route calls the configured SelfNarrative with `current_topic=prompt[:100]`. Its original Reader query is `WHERE LOWER(content) LIKE LOWER(?) ORDER BY created_at DESC LIMIT ?`, with parameters `('%' + current_topic + '%', 5)`. There is no tokenization or semantic matcher on this path. SQL wildcard characters are not escaped: this is a SQL LIKE pattern, not a universal literal-string contract. The proposed ASCII strings contain neither `%` nor `_`, so they exercise the ordinary substring case only.
5. A nonempty narrative formatter return is appended separately to `belief_text`. The eventual `voice_prompt` includes this interior text. Original `VoiceClient.speak()` places that full prompt in the payload's user-role message before invoking its injectable request function. Capture that actual payload; an internal `belief_text` observer alone does not establish delivery to this boundary.

Historical source is consistent with this path. Commit `ae5adaa7eb0c8449803ae30d87b551c339a6fcc5` (11 May 2026) introduced the formatter and `prompt[:100]` route injection together. Commit `14038914e1f814e0b8f5f0df50785641c5937b5d` added the real ProblemMemory transition hooks and moved narrative construction earlier for shared ownership. The older `SELF_NARRATIVE_SPEC.md` is explicitly a draft and describes a simple case-insensitive LIKE filter, with semantic matching deferred to observation. These sources explain implementation provenance; they do not settle current relevance policy or make a prefixed-query omission a new defect.

## Smallest discriminating observation sequence

Use one fresh clean #505 checkout, one temporary canonical substrate, one original SelfNarrative, one original ProblemMemory and one actual AppState/app. Call the original producer exactly once:

- Title: `your attention continuity`
- Description: `Track attention continuity across successive exchanges.`

Do not seed `narrative_log` directly, synthesize the hook text, reopen the problem, update either measured row, replace a Reader return, or rewrite a formatter result. Require the actual open ID, successful original tag generation and a committed `problem_opened` row with that source ID before the first request.

Then make exactly three original `/api/chat` requests against the same stored problem and narrative:

| Observation | Exact prompt | Source prediction: ProblemMemory selected IDs | Source prediction: narrative-query rows | Source prediction at model user-message boundary |
|---|---|---|---|---|
| Exact-title baseline | `your attention continuity` | The one actual problem | One actual row | Actual problem block and complete `Beginning to track open problem: 'your attention continuity'` sentence both present |
| Natural prefixed request | `Tell me about your attention continuity` | The same actual problem | Empty successful query | Actual problem block remains; complete narrative sentence absent |
| Restored exact-title control | `your attention continuity` | The same actual problem | The same actual row | Both contributions present again |

These are predictions, not results. The natural request adds only a prefix; it retains the complete title and both meaningful matching words. All prompts remain below 100 characters and contain `your`, keeping the source-predicted classifier side INSIDE. The third request tests recoverability on unchanged source rows, rather than adding a new semantic variant or using a newly created narrative. The study does not measure truncation, wildcard behavior, all paraphrases, the five-row cap, or natural-query prevalence.

## Actual consumers and declared fixture boundary

Retain the existing proven isolated Flask graph: real WorldModelState with original BeliefRetriever, erosion, activation, promoter and harmonizer; real MembraneState, classifier, router, SelfModel and BehaviouralSelfModel; real FocalSet/WorkingMemory behavior; real ToolCaller/ToolRegistry; and real VoiceClient with only its transport callback replaced. Attach the actual shared ProblemMemory and SelfNarrative. No full application builder, scheduler, background faculty worker, external model, embedding model, native browser or GUI consumer is required. Dynamic state and unrelated optional faculty fields may retain the declared absent values of that graph; do not claim full boot execution. The source boot relationship is verified separately.

Use original canonical initialization, retaining the seed beliefs' timestamps, pause flags, locks and content. Do not manufacture an empty beliefs pool merely to simplify this narrative question. Real retrieval can update belief use counts through original erosion calls, and FocalSet can perform its separate retrieval. Capture those legitimate calls and store changes; the entire fixture database is not expected to stay byte-identical. The open-problem row and its narrative row must remain unchanged through all three observations.

Use a fresh non-admin Flask session for each request, while keeping the app, owners and measured rows the same. Use the ordinary Philosophical path, no `is_probe` bypass and no threshold patch. The optional VoiceEngine is absent in this declared graph, so its stored-answer short circuit cannot suppress the measured compose call. Preserve the original AppState default rather than attributing that absent service to live host configuration. Keep the isolated environment's chat memory, provenance retry, tag feedback, semantic retrieval, optional operator/faculty flags, ablation and workspace modes off/unset as declared; restore the incoming environment afterward. No host setting is changed.

The `_assemble_chat_blocks()` workspace selector operates on its listed auxiliary blocks; this narrative contribution is appended through `belief_text`, outside that selector. Still capture the actual assembled payload and relevant flag values. This observation makes no tokenization/provider-context-window claim. A neutral fixed transport response such as `Observation recorded.` must contain neither the title nor the narrative marker. Require exactly one original speak and one transport callback per request. The route's admin-gated memory and retry paths must not manufacture copies of an earlier narrative-bearing response.

Do not patch clocks. Retain the real problem/narrative timestamps, status/request timestamps, raw age strings and complete payloads. Restoring the exact query need not reproduce an identical age suffix or complete payload. The invariant is the unchanged row and its actual content contribution, not global byte equality.

## Required evidence and failure discrimination

Record complete values, not only booleans: producer arguments/return; original tag-generator return and stderr; all stored problem/narrative fields; per-request actual trimmed prompt and current_topic; original matcher results; original problem formatter output; original narrative Reader SQL, parameters, returned rows, exceptions and formatter output; real classifier/router outputs; all canonical I/O; all original VoiceRequests and complete transport payloads; HTTP bodies; conversation rows; diagnostics; and cleanup. Confirm object identity among the producer, both consumers and their shared canonical owners. Label explicit observer reads separately from production reads.

Outside the production catches, require:

- One successful original open and exactly one committed original narrative hook. Its `source_id` equals the returned problem ID; successful tag generation matches persisted tags. The tag fallback prints to stderr and cannot be detected solely by checking the error ring.
- Three successful original matcher calls and three original problem-format calls for that same ID, with the actual problem block present in every captured user-role payload.
- Three successful original narrative queries with the exact source-generated patterns and results. An exception swallowed into `''` is not healthy empty retrieval. Assert no caught or observer exception and retain the actual diagnostic record/sink call counts.
- Three original narrative-format calls and three original transport payloads. The complete stored narrative sentence occurs exactly once in the first and third user-role payload and zero times in the middle payload: predicted counts **1/0/1**. It occurs zero times in all three system-role messages. Title presence alone cannot satisfy this assertion because the raw user prompt and separate ProblemMemory block contain it in every case.
- The same open/narrative row bytes by value before and after each request; actual request conversation rows are retained. No constructor defaults, observer reads, errors or unrelated retrieval writes are silently counted as the target contribution.
- All Writers drained and closed through original cleanup, no surviving managed worker, restoration of instance/class method resolution, globals, environment, registry and profiler bindings, and unchanged runtime/instrument files plus a named external-path inventory. State exactly where profiling begins and which Python threads/code entries it observes.

Use the established isolated error-channel helper, redirected named log destinations and recorded fixed-session-secret provider; keep their claims within their actual scope. Named error functions being preserved is not proof they executed. Guard and count Python socket connection attempts and embedding model entry. Record any attempted operation even when a production catch suppresses its exception. Normal local file/SQLite/Flask execution is real activity and must not be described as no host activity.

Freeze the instrument before author/root/independent runs. Save complete raw receipts and enumerate every difference before any semantic projection. Normalize only independently validated volatility, including timestamps/age relationships and temporary/session identifiers where justified; never normalize the chosen prompt, SQL pattern, matcher result, narrative presence/absence or measured persisted-row changes. Full normalized equality and a chosen semantic projection are different claims.

Retain the established three output-refusal controls: runtime-contained destination, existing sentinel and dangling symlink. They must refuse before fixture construction and preserve destinations and runtime inventory. These preflight controls are not additional cognitive observation cases.

## Scope conclusion

Proceed only as a bounded characterization of one actual producer feeding two parallel consumers. The incremental evidence is the same stored row's provenance and the actual same-topic exact/prefixed/restore path, with the other problem-context route preserved. The direct formatter rule and positive route delivery are already known and should not be presented as discoveries. If implementation cannot preserve the real parallel consumer or distinguish healthy empty lookup from a caught failure, revise the instrument rather than claim success from missing text.

No model uptake, conversational benefit, host activation, frequency, current relevance contract, autobiographical completeness, global memory loss, new defect classification, selected remedy, production change, merge, deployment, authority revision or Gate 0 advancement is implied. This protocol reserves no publication number and executes no fixture. Root's active G-51 work and the separately marked G-59 boundary audit remain untouched.
