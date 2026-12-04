# NEX continuity ledger for sets 11–20

December 4, 2026 · Baseline [PR #538](https://github.com/kron777/Nex_v5.0/pull/538) at `f35f7dd0` · Integrated code at `9baf097`

Each row pairs one source finding (LEARN) with its functional change (DEV) and regression test. The ten sets cover DEV 51–100. The additional integration commit exercises recovery through Fountain and refreshes receipts across selectors. It earns no extra DEV count.

## Verification

The focused comparison ran the same 73 cases against both source trees. On the baseline, 69 failed and 4 passed. All 73 passed on the integrated branch. The comparison includes tests for newly introduced interfaces and tables, so the failure count is not a defect count. Tests use temporary databases and a simulated model transport.

RDO intake and Extrapolator cycle `obj_8589b72de36866bb_r000001` enumerated 21 advisory obligations. Its unresolved planning items are separate from the repair count. Watcher compared 22 static observations per snapshot and reported zero findings. Neither tool observed live runtime behavior.

Startup creates the dormant handoff slot and recent World Bridge receipt table. Older in-memory reservations cannot be reconstructed. Delivery can repeat if the process stops after a response but before the receipt commits. A shutdown that forbids optional writes keeps World Bridge acknowledgement in memory only. No merge or deployment was performed.

## Set 11 · Dormant handoffs · `56188b4`

| DEV | LEARN finding | Functional change | Regression |
| --- | --- | --- | --- |
| 51 | A restart discarded the pending candidate. | Recover the outstanding slot on the first prompt or wake. | [restart recovers without reserving another](../tests/test_dormant_recovery.py#L22) |
| 52 | A reservation could outlive a failed handoff write. | Reserve and publish in one Writer transaction. | [reservation rolls back on ignored handoff](../tests/test_dormant_recovery.py#L39) |
| 53 | Belief identity alone cannot distinguish successive reservations. | Match the reservation token before deleting a receipt. | [stale receipt cannot remove replacement](../tests/test_dormant_recovery.py#L48) |
| 54 | A refused acknowledgement could look consumed. | Keep the candidate available until deletion commits. | [ignored ack is retryable](../tests/test_dormant_recovery.py#L56) |
| 55 | A pending retired belief could block the next valid candidate. | Revalidate membership and retire stale slots before reserving again. | [retirement does not block next wake](../tests/test_dormant_recovery.py#L66) |

## Set 12 · Dormancy scans · `dc8e275`

| DEV | LEARN finding | Functional change | Regression |
| --- | --- | --- | --- |
| 56 | N observations contain N−1 intervals. | Compute mean spacing from the actual interval count. | [mean gap is between observations](../tests/test_dormancy_scan.py#L21) |
| 57 | Future creation times inflated the silence threshold. | Exclude future observations from the baseline and scan. | [future data cannot starve scan](../tests/test_dormancy_scan.py#L26) |
| 58 | The oldest 50 beliefs monopolized every scan. | Visit unscored beliefs first and rotate by last score time. | [scan rotates past initial batch](../tests/test_dormancy_scan.py#L32) |
| 59 | Recently used rows could hide the few silent candidates. | Filter before limiting and reject superseded flags during retrieval. | [recent rows do not hide small eligible tail](../tests/test_dormancy_scan.py#L39) |
| 60 | A reference could land while a scan was writing. | Recheck activity, tier and reservation status in the write and count accepted changes. | [reference between read and write is not counted](../tests/test_dormancy_scan.py#L50) |

## Set 13 · World Bridge receipts · `07d9ad2`

| DEV | LEARN finding | Functional change | Regression |
| --- | --- | --- | --- |
| 61 | Recent deliveries vanished on restart. | Restore the last 15 tracked fingerprints in acknowledgement order. | [only deliveries survive restart](../tests/test_world_bridge_delivery.py#L35) |
| 62 | In-memory success could precede a failed write. | Commit the log and bounded history before updating the in-memory receipt. | [receipt failure rolls back and retries](../tests/test_world_bridge_delivery.py#L45) |
| 63 | A line prefix could pass as a complete delivery. | Require each exact rendered bullet in the receiving prompt. | [receipt requires exact rendered line](../tests/test_world_bridge_delivery.py#L58) |
| 64 | A modified or unrelated stage could acknowledge an existing log row. | Check selector ownership, serialized payload and selection count. | [receipt bound to selector and logged payload](../tests/test_world_bridge_delivery.py#L67) |
| 65 | Two selectors could claim a single tracked delivery. | Reject duplicate claims inside the transaction and refresh peer receipts on staging. | [competing stages cannot both claim delivery](../tests/test_world_bridge_delivery.py#L78) |

## Set 14 · World input text · `791a39c`

| DEV | LEARN finding | Functional change | Regression |
| --- | --- | --- | --- |
| 66 | An absent title discarded an otherwise useful body. | Accept body-only events and include the ellipsis in the length limit. | [body only uses readable text and honours cap](../tests/test_world_bridge_payloads.py#L14) |
| 67 | Embedded markup and newlines changed the rendered bullet. | Normalize titles to a single readable line and decode entities. | [single line title survives receipt matching](../tests/test_world_bridge_payloads.py#L21) |
| 68 | A short summary prevented a usable description from being read. | Try subsequent body fields and omit empty records. | [fallback to next useful field](../tests/test_world_bridge_payloads.py#L25) |
| 69 | Non-object internal payloads could abort selection. | Skip the malformed internal event independently. | [wrong internal shape cannot abort batch](../tests/test_world_bridge_payloads.py#L32) |
| 70 | Missing or mistyped metrics produced misleading state. | Validate counts and running status and omit invalid optional metrics. | [invalid metrics do not fabricate state](../tests/test_world_bridge_payloads.py#L36) |

## Set 15 · World input selection · `b412099`

| DEV | LEARN finding | Functional change | Regression |
| --- | --- | --- | --- |
| 71 | Many rows from one poll shortened estimated cadence. | Use distinct poll times for the mean interval. | [same second poll batch does not collapse cadence](../tests/test_world_bridge_delivery.py#L89) |
| 72 | An equal-time insert could replace the observed event. | Select an exact event ID and payload in a single ranked read. | [identity frozen even for equal timestamp insert](../tests/test_world_bridge_delivery.py#L99) |
| 73 | Duplicate rows consumed the five selection slots. | Apply the selection limit after fingerprint filtering. | [dedup does not spend selection slots](../tests/test_world_bridge_delivery.py#L111) |
| 74 | One long event blocked later entries and bullet overhead was uncounted. | Skip entries that do not fit and charge for each complete rendered line. | [budget includes bullets and skips oversized entries](../tests/test_world_bridge_delivery.py#L120) |
| 75 | Invalid internal events consumed the two internal slots. | Apply the internal quota to renderable selections only. | [only renderable internal events spend quota](../tests/test_world_bridge_delivery.py#L130) |

## Set 16 · Focus consistency · `eaa061d`

| DEV | LEARN finding | Functional change | Regression |
| --- | --- | --- | --- |
| 76 | An empty candidate pool left an old focus active. | Clear the observed pointer only if it has not been replaced. | [absent focus clears persisted pointer](../tests/test_focus_consistency.py#L29) |
| 77 | The chosen problem could close before publication. | Revalidate open state and title before publishing focus. | [stale selection is not published](../tests/test_focus_consistency.py#L36) |
| 78 | A rename could attach a thought to another topic. | Bind the append to the chosen title and reconcile focus after the tick. | [rename during observation does not misattribute thought](../tests/test_focus_consistency.py#L43) |
| 79 | Invalid history looked like a fresh problem with zero observations. | Skip publication when history cannot be read reliably. | [malformed history is not published as zero](../tests/test_focus_consistency.py#L53) |
| 80 | Title underscores and percent signs acted as SQL wildcards. | Use literal substring matching for focus connection counts. | [keyword wildcards are literal](../tests/test_focus_consistency.py#L59) |

## Set 17 · Focus notifications · `b1cf55a`

| DEV | LEARN finding | Functional change | Regression |
| --- | --- | --- | --- |
| 81 | Scored observations could change before a ping. | Compare the original evidence under the Writer lock before changing state. | [changed evidence invalidates stuck decision](../tests/test_focus_consistency.py#L67) |
| 82 | An ignored session or message insert could leave a false stuck state. | Roll back the complete transition on an incomplete notification. | [ignored ping rolls back state and session](../tests/test_focus_consistency.py#L79) |
| 83 | Malformed observations and nonfinite similarity could trigger a ping. | Require valid text and finite pairwise scores. | [invalid similarity never counts as stuck](../tests/test_focus_consistency.py#L88) |
| 84 | Future messages could silence current requests for help. | Bound both cooldown reads by the same observed time. | [future ping does not silence present](../tests/test_focus_consistency.py#L97) |
| 85 | Invalid cooldown settings could disable checks or stop a tick. | Use the default interval for malformed, negative or nonfinite values. | [invalid cooldown reverts to default](../tests/test_focus_consistency.py#L108) |

## Set 18 · Observation history · `2872ab4`

| DEV | LEARN finding | Functional change | Regression |
| --- | --- | --- | --- |
| 86 | Malformed entries could be silently discarded during truncation. | Validate the full history while retaining legacy text entries. | [damaged entries are never rewritten](../tests/test_observation_integrity.py#L23) |
| 87 | Empty observations changed memory and its recency. | Treat blank input as a no-op. | [blank input does not touch history](../tests/test_observation_integrity.py#L31) |
| 88 | A refused update still reported a successful append. | Check the affected row count and return the committed count. | [ignored update reports committed count](../tests/test_observation_integrity.py#L37) |
| 89 | Clock rollback could move a problem backwards in recency. | Preserve the most recent touch while recording actual observation time. | [clock rollback keeps lru monotonic and legacy text](../tests/test_observation_integrity.py#L43) |
| 90 | Zero or negative limits gave unintended slicing behavior. | Reject invalid retention limits before any mutation. | [invalid retention cannot truncate history](../tests/test_observation_integrity.py#L54) |

## Set 19 · Problem lifecycle · `08dfbda`

| DEV | LEARN finding | Functional change | Regression |
| --- | --- | --- | --- |
| 91 | An ignored insert could reuse a previous row ID. | Require one inserted row before emitting an opening narrative. | [ignored open has no identity or narrative](../tests/test_problem_lifecycle.py#L24) |
| 92 | An ignored close could produce a fictitious resolution. | Check the transition count before recording a closure. | [ignored close has no resolution](../tests/test_problem_lifecycle.py#L32) |
| 93 | A focus update from another producer went stale in the cache. | Refresh the open timestamps on each tick. | [tick sees other producers](../tests/test_problem_lifecycle.py#L42) |
| 94 | Historical queries distorted cache age and could report negative ages. | Use elapsed monotonic time for cache age and bound problem age at zero. | [historical clock does not corrupt age](../tests/test_problem_lifecycle.py#L50) |
| 95 | Unreadable observation history looked empty to prompt consumers. | Expose an invalid-history flag and suppress that prompt block. | [invalid history is visible and excluded from prompt](../tests/test_problem_lifecycle.py#L57) |

## Set 20 · Question replay · `d47d47b`

| DEV | LEARN finding | Functional change | Regression |
| --- | --- | --- | --- |
| 96 | A supplied epoch time was silently replaced by wall time. | Use wall time only if no reference time was provided. | [epoch reference is not replaced with wall clock](../tests/test_problem_lifecycle.py#L73) |
| 97 | Future questions counted toward the three-question pool. | Apply both creation-time bounds before computing pool size. | [future questions cannot satisfy minimum pool](../tests/test_problem_lifecycle.py#L79) |
| 98 | Damaged history masqueraded as a never-injected question. | Exclude that record without losing the remaining pool. | [corrupt history does not look never injected](../tests/test_problem_lifecycle.py#L86) |
| 99 | Invalid timestamps could abort selection or bypass cooldown. | Validate each tagged receipt and include timestamp zero in cooldown checks. | [bad or recent receipt is local to its question](../tests/test_problem_lifecycle.py#L94) |
| 100 | Equal-priority questions depended on database iteration order. | Break ties by creation time and ID while retaining eligible closed questions. | [ties use creation order and keep closed questions](../tests/test_problem_lifecycle.py#L102) |

## Integration checks

[Restart and abandoned prompt through the normal transport](../tests/test_dormant_delivery_caller.py) · [Bounded delivery history](../tests/test_world_bridge_delivery.py#L140)
