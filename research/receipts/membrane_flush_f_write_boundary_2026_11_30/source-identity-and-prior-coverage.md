# Additive source-identity and historical-scope review — 30 November 2026

The original [G-95 source fixture](../../NEX_MEMBRANE_FLUSH_F_WRITE_BOUNDARY_2026-11-30.md) and archive at 2b7e0cefcefc1c7c6e81d4e2305971a794d36e95 are unchanged. This second review does not repeat the measured cases.

## Stronger source identity

A Python AST read of the archived driver constants (no experiment execution) retrieved MEMBRANE, LOG, STEP_F, RUN, WORKER in that order. The connector independently reread the three exact source blobs at 997d8dac1a2272ba2a8219f2a966a1bda84abba8, sliced the five named sections with trailing whitespace trimmed and exactly one terminal LF, concatenated them in that order, and created a UTF-8 Git blob. This blob exactly matches the locally computed Git blob SHA-1 of the archived driver's concatenated literal UTF-8 bytes. This strengthens the original length/FNV check; it is not independent reproduction of the runtime study.

- Exact joined source packet: 5,966 UTF-8 bytes, 5,962 Unicode characters.
- Local SHA-256: 475eabceba0853d1c146a5c4cf3749113a88155841f9deec50c8ba4b5630d256.
- Local Git blob / connector-created blob: aadab34bddc707f81b838dbb6ec0aba4feed5226.
- [Source packet](source-extracts.txt) preserves the exact concatenation. The packet is historical extracted source, not a runtime module.

| Fragment | UTF-8 bytes | SHA-256 (local archived literal) |
|---|---:|---|
| Membrane | 2121 | d7d1c997d4a412d44ba18ad40949ca5745c973711c9cf87faf3ffd7e1f1f7776 |
| _log_event | 545 | d17ccb5d92d6671aee0429ee8121fed9167fc11df26f6d5d87cc9d24c878669d |
| step_F | 600 | e0256fac24be8600a8475daee884e8543aff278ecaba6bddde19cf3980bbbcfe |
| run_pipeline | 1732 | e85fe8b975e4fcd5557c63f42e14780a403cba23a0a9e9c363a10eef450338e1 |
| _accumulator_loop | 968 | db009556008b9f3d8a8e2957bec2a7e10ad53b3299554ba9140e2a4e4f941277 |

## Historical coverage qualification

Read INDEX §§107–108 and [29 November cross-stage report §§12–13](../../NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md) at parent 2b7e0cef, report blob 21f26b1d94ceb7d3dd7fd13728f844458198f921. Those already record PR #486's real A–F/tree/Membrane with test Reader/Writer/cursor: one F write refusal after partial mutation returns 0, suppresses callback, advances cursor on orderly shutdown and skips the row on restart. Separate 49-row and repeated 50/100 checkpoint failure controls already characterize replay. The older report also describes actual Writer's per-request transaction semantics by source review; its fixture owners were doubles, not canonical runtime owners. Credit these findings; no new cursor-only study is necessary. The new G-95 fixture differs: it directly runs the accumulator worker around a two-branch second-F refusal, measures complete equal seven-entry batches and unequal successful F/hook counts, and makes explicit empty-provenance/fallback distinction. It uses weaker adapters for upstream tree and A–E; do not treat it as an upgrade of #486's A–F coverage.

Narrow the original proposed follow-through: the distinct unexecuted question is a joined real canonical second-F-refusal → original accumulator decay/flush → original Stage-3 observer and full stores study, crediting the existing #486 cursor proof. Include the real cursor only if needed to join the same measured turn; do not repeat prior standalone replay/cursor cases. No new behavior contract or atomicity/feedback policy is selected. Actual canonical execution needs an isolated exact-runtime checkout and reviewed fixture; that checkout and the prior Work scratch environment are unavailable in the current execution environment. Host incidence remains UNKNOWN. G-95 stays OPEN / contract unknown. No runtime change, merge or Gate 0 advancement.

Separate CI metadata at review: predecessor G-73 run 46502074037 cancelled; no test count claimed. Original G-95 publication run 46502969374 in progress at this read, no outcome assumed. The independently reread completed 6165b8a job and §201 job are recorded in the earlier report.
