# Phase 0 — M1 retry multiplicity and chronological identity (1 December 2026)

Runtime pin #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8; #506 parent f19d4ead71b268e3a095a56f3a7557f02e0de7f6. Manual-only isolated research. No numbered section or runtime change.

## A/B — study and prediction

Reuse prior verifier-produced rows from matching 30,558-byte receipts (SHA256 416e52a9bfb5f8532b572e6d45641da48d500229fc3072607d71e42587a00c60). Earlier M1 producer/consumer study showed unavailable score1/NULL actual and measured near-antipodal .9990000128746033/marker give equal request arguments. The 1 December continuity ledger additionally reports canonical verifier retry after a refused prediction UPDATE: one committed surprise row before retry, two after retry for the same prediction ID. Decoder count changes 1→2; equal-score confidence stays 0.92. Raw canonical receipts not independently reviewed here. Work owns separate tag-time context capture; do not duplicate. Predict M1 counts each eligible retry row without distinguishing repeated prediction from separate predictions. Counterexamples are different observation text or an excluded score/time row.

Original tools/metacog_digest.py blob e94f1eeddf3c82da3f1b74af21200a9f6883edf6, selected functions _collect_salience_peaks through run_once, fresh remote source span length 3646/FNV 6c9d90c0 matches local archived extract SHA256 7185cf377aab35d89805127e6590efae2c8419f82cef0ee2d4c66b5267b27738. SQL selects prediction_type, score, predicted/actual content and triggered_at, not event ID or prediction ID, ordered only by triggered_at. It selects eligible rows strictly above .8 within (start,end]. It formats score to two decimals, time to minute, uses actual or predicted fallback, stores peak_count=len(peaks). No deduplication or response provenance reconstruction here.

## C — two discriminating fixture checks

10 multiplicity cohorts × two complete executions. Replay earlier historical missing and near-antipodal rows; added second rows explicitly synthetic. Hold timestamp, window, response and flags fixed except labeled controls.

| Case | Peak count |
|---|---:|
| Single missing | 1 |
| Duplicate same prediction | 2 |
| Distinct prediction | 2 |
| Single observed | 1 |
| Mixed missing/measured same prediction | 2 |
| Mixed distinct | 2 |
| Different text | 2 |
| Aligned extra excluded | 1 |
| Exact lower-bound extra excluded | 1 |
| Flag off | 0 |

Four two-row cases (duplicate same ID, distinct IDs, mixed same and mixed distinct) give identical complete request arguments and stored summary. Each eligible case makes one capture and one summary; source rows unchanged. Different text changes request, while aligned score0 and lower-bound cases leave the one-row request unchanged. Full paired 38,733-byte receipts match SHA256 6a7c1a22570fa0740bcbb8a2a1796001a73afb42c4b06055bc7ccc027f3212ec. First attempt incorrectly assumed the text control would occur last at equal timestamp; failed source and stderr preserved. Corrected to require exactly one different line, not its tie position. This was an oracle error, not runtime failure.

Follow-up: 6 timestamp/identity cohorts × two executions. Keep same two payloads and response, vary only ID assignment or sub-minute timestamp.

| Case | Prompt line order |
|---|---|
| Equal timestamps, marker id1 | other/marker |
| Equal timestamps, other id1 | marker/other |
| Strictly earlier marker | marker/other |
| Strictly earlier marker, IDs swapped | marker/other |
| Strictly earlier other | other/marker |
| Strictly earlier other, IDs swapped | other/marker |

Every rendered timestamp is the same minute; complete request arguments differ with line order. Every stored summary is identical (fixed response). The tie observation is specific to this schema/query plan; SQL has no explicit secondary order, so do not assert a portable tie-break guarantee. Full paired 26,960-byte receipts match SHA256 8b329a985edac71ae3345fdd09829f438068ec32c58b19abbd4523d521e46511. Both existing-output refusals exit1 and preserve receipt hashes. Python3.13.5 SQLite3.46.1 UTC. Both studies execute exact selected original M1 methods, partial exact DDL, synchronous in-memory SQLite adapters, controlled clock/local flag, synthetic VoiceRequest/register, fixed capture response. No original verifier retry, canonical Writer/Reader, complete VoiceClient, actual model, host, independent reproduction or production evidence.

## D/E — learn, next, reopen and owner wording

Peak_count counts eligible stored rows, not independently originating predictions, observations or causal episodes. Equal score and prompt do not establish equal provenance. The follow-up separates row identity from visible ordering: a model could receive different order without a visible difference in time or score. Fixed reply deliberately cannot demonstrate changed model judgment. Stored summary is likewise not an event-identity receipt. No policy decision: repeated evidence or order may legitimately matter, and governing intent is not established. Reopen if source, governing contract or canonical producer/reader evidence changes. Next discriminating canonical check: feed already measured real retry rows to manual-only M1 with original canonical Reader/Writer and actual VoiceClient request capture, compare raw event IDs/prediction IDs/counts and complete model input against separate-prediction and strict-time controls. Do not rerun completed retry producer solely to create synthetic data; reuse its actual stored rows when available. Canonical checkout/venvs absent in this environment, so this remains open. No live CLI, scheduler, chat integration, schema/flag/production change, merge or Gate0 change.

Docs-owner additive wording: At exact #505 selected-source M1, eligible replay multiplicity changes peak_count1→2. Same-prediction vs distinct-prediction rows and mixed unavailable/measured rows can produce identical two-line evidence and stored summary; count is not independent prediction count. Equal-timestamp row-ID assignment changed full prompt line order on the fixture; strict chronology held under swapped IDs, though all displayed times were the same minute. Capture-only result, no model judgment or canonical execution claim. Preserve first failed oracle and both full receipt pairs. M1 remains manual-only. Shared documents intentionally unchanged to preserve pending owner patches; integration remains pending, §202 reserved.

Prior exact publication CI46572863923/job142387997424 completed on merge d869fc2144a4b369ca9321fbca44e7e2322124a0 of f19d4ead into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed, 7 skipped, 5 xfailed, 86 subtests, 202.64s, zero intentional deselections; baseline OK. Completed job log separately read. This is not CI evidence for the new research.

Full local reproducibility archive nex-m1-retry-multiplicity-evidence-20261201.tar.xz (12,584 bytes), SHA256 6f1505149d3bd3642e87a57cf2e311c39cd8a0cd76db7097e46f8c18bd754124, Git object identity ceac3095ed85595879a9fb3c8a32d985246f32fb. Attached separately to the continuation response, not represented as uploaded to Git. Contains original failed oracle, two complete paired receipts, drivers, prior receipt pairs, exact selected source, schema excerpts, refusal outputs and manifest. Replay TZ=UTC python multiplicity.py NEW.json or TZ=UTC python ordering.py NEW.json. Never overwrite a receipt.
