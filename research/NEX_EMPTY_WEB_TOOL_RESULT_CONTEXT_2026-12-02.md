# Empty web transport result and tool attribution — TE57

2 December 2026, Cycle7 DEV5/5, Phase0. Advance ledger sequence608, block 50f7dcd2-aac3-457b-b85d-359332f8e753. Runtime #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8.

## A/B — trace and decision
Prior TOOL15 compared normal and refused transport and identical INFO logs. INDEX §148 established source URL/trust/role placement; §194 actual belief lookup healthy-empty vs refusal is another tool. Pinned tools.py L141–213/263–267, tool_caller.py L65–113, server.py L1912–1950/2740 and 2791; run.py L791–792 and server.py L1095–1096 factory wiring. Named tests/test_tools.py includes allowlist, redirect and nonempty formatter cases, no empty-output case found; no exhaustive coverage claim. Question: normal transport but no text after stripping tags, does success-only context consumer inject an empty result and retain tool attribution? Same explicit allowlisted URL, same mocked opener, only bytes of body differ, fixed prior context. Prediction yes, reverse means preserve actual distinction. Stop after paired control and repeat. No network or market.

## C — measured effects
| Body | Actual ToolResult.success | Output | Selected context added | Computed used_tool |
|---|---|---|---|---|
| `<p>Fixture observation received.</p>` | true | Fixture observation received. | Tool used: web_fetch / Result: Fixture observation received. / Answer the question using this information. Be direct. | web_fetch |
| `<p>   </p>` | true | empty string | Tool used: web_fetch / Result: [empty] / Answer the question using this information. Be direct. | web_fetch |

Four original registry execute/web_fetch and caller selection/kwargs/prompt calls, four selected route body and attribution-expression executions across two same-environment runs. Same one opener call per case with timeout10; INFO ring one per case, absent disk sink at checkpoints. Both successful, error empty, same URL; actual selected route adds text even for empty result. Two actual volatile timestamp leaves retained, printed projection byte-identical. Six span checks; prior archived source files verified against pinned blob IDs. Original Watcher TE57-C1 TEST_PASSED, native RDO/Extrapolator BLOCKED. No full app, model, HTTP, actual message write/response or trace execution. Registry registration and allowlist subset substituted, original URL parser, caller constants copied; mock returns byte stream, no HTTP status measured. No independent reproduction.

## D/E — remedy and propagation
No remedy authorized. Transport returning normally, having usable evidence, and proving the operator's task completed are distinct. Existing attribution indicates success flag, not evidence sufficiency. Empty content may legitimately be reported as an empty retrieval; this is not an approved definition of failure. Open question: does an actual model response or operator interface qualify that emptiness? Full route evidence and governing intent would settle, not more mock transport cases. Manual-owner wording: tag-only successful fetch enters selected context with empty Result and success-derived tool attribution; no model uptake, persisted or displayed attribution measured. Preserve original semantics pending authority; no production/hardware or Gate0 change. Benefit: measured evidence boundary, not deployed behavior. Manual integration and full scans pending.

Archive nex-cycle7-dev5-57.tar.gz SHA256 b5e7ca3542cbfe2b75265f05d53cb72741851857bed32ede3864d8249c3482d6,22 manifest entries verified. Extract in fresh directory, verify manifest and run PYTHONDONTWRITEBYTECODE=1 python probe.py fresh-run. Raw timestamp differences retained.
