# TOOL-OUTCOME-15 — Operator diagnostic evidence of bounded tool execution

1 December 2026. Phase 0, Gate 0 pending. Advance card recorded in shared continuity ledger sequence 468. Actor: scheduled investigator, two disposable invocations only; no production, hardware, flag, merge or governance changes.

## Question and decision

INDEX §194 and E-08 already establish narrower result/attribution/fidelity boundaries; do not repeat those route experiments. New decision: can an operator rely on the generic INFO execution message as evidence of successful tool outcome? If the original diagnostic consumer differentiates the same-input positive and failed-transport cases, reuse that distinction; otherwise require independent outcome evidence, subject to approved policy. Prediction: ToolResult.success differs while the diagnostic content does not. Stop after the paired control.

## Source and execution

Exact #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8: theory_x/stage_capability/tools.py blob b00052d6286d23b58599bfc463ebf051b0c08668 lines 61–67 (107 bytes FNV-1a f8816bb7), 135–213 (3561 bytes FNV-1a 898b4454); gui/server.py blob ecaa6982544e883a50dbf85c5de1e10f74180c67 lines 1305–1311 (284 bytes FNV-1a 801e486b). Extracts matched fetched lengths/checksums. Original errors.py and Watcher ledger/evidence module Git blob identities reverified. Source-only factory read: run.py 791–792 and gui/server.py 966,1059,1095–1096 instantiate registry/caller, standalone with_tools defaults True. Chat route 1918–1937 records success separately with default-off trace and injects only successful results; 2740–2791 assigns successful tool name only to stored/returned message attribution. These chat paths were not executed in this probe.

Actual selected execute/_web_fetch and recent-handler bodies, fixture registry wiring (not actual constructor), reduced allowlist containing original arxiv.org entry, explicit URL bypasses fallback helpers, substituted urllib opener and request/jsonify. Separate processes, actual errors module with contained disk destination and real timestamps. No network request, Flask, full application, physical action or model call.

| Controlled case | ToolResult.success | Output | Error | INFO events after | WARNING+ | Disk file |
|---|---|---|---|---|---|---|
| Synthetic positive GET | true | Fixture observation received. | empty | 1 | 0 | absent |
| Same URL, opener raises OSError | false | empty | controlled transport refusal | 1 | 0 | absent |

Two selected producer calls, two substituted opener calls (same URL, timeout 10), four selected recent-handler calls. Before events empty. Both after messages are exactly `tool web_fetch executed: {'url': 'https://arxiv.org/abs/fixture'}`, source tools, INFO, null traceback. Raw timestamps 1796155341 and 1796155342 differ; all other event fields equal. No full raw equality claim. Failure caught inside _web_fetch returns normally to execute, which records INFO. INFO is excluded from WARNING+ ring and disk by design, not evidence of a disk failure.

Actual Watcher source/test ledger: selected diagnostic transport passed in both; success implication failed in negative control. Local criterion TOOL-OUTCOME-15 is not native RDO intake. Native RDO/Extrapolator remain OPEN: named workspaces absent and git ls-remote DNS failure; no substitute counts as native execution. No independent reproduction or live evidence. Prior exact a6d74156 CI46722978665/job142913320860 completed on merge03e4d33a into a5648e35: 3079 passed, 7 skipped, 5 xfailed, 86 subtests in 200.11s. c4749479 CI46722240700 cancelled; no counts assigned. New-head CI not yet verified.

## A–E review and manual-owner wording

Trace: selected tool -> result and INFO -> selected diagnostic endpoint. Connection: normal return does not imply success. Effect: same diagnostic content despite opposite results. Remedy: none authorized; INFO may intentionally record attempted execution. Propagation: trace and tool_used distinguish success separately in source, while §194 shows even success is not necessarily successful data access. Do not interpret execution INFO or absent warning as successful task completion; current registry offers bounded fetch, arithmetic and belief query, not physical actuation. This is improved evidence interpretation, not deployed behavioral benefit. Reopen if a distinct actual reader joins durable outcome evidence or approved semantics change. Close this fixture lane; next source-only candidate is existing commitment/task status readout vs evidence of discharge, credit #504 and existing receipts before selecting another probe. Shared manual owner integration and full repository scans pending.

Evidence archive nex-tool-outcome-evidence-20261201.tar.xz, 13956 bytes, SHA256 1b9480c42d25a68d7cbaa56ecf4df410801102fdabfe229324e4fcd40310667e, 15 checked manifest entries. Positive raw receipt 48e33d35306e816fb94508032ca0c9c9b68f0aa29b95469ae960b6ad4753a5ae; failure f9f1723998376470e690d445d676329da8075e7d324f7eaf0a5fe2e8c37496fa. Archive retained with continuation result, not in repository.
