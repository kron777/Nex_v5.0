# Development method lessons and a proposed Claude development environment

**Date:** 29 November 2026.

**Status:**
- **Part A:** a method record, drawn from evidence gathered today.
- **Part B:** a *proposal* only. Nothing in it is installed. Each item needs founder approval.

**Authority:** none. The governance hierarchy (Founder Sign-Off > Frozen V2.1 Specification > Runtime Truth > Roadmap), Phase 0 / Gate 0 and the frozen S-01–S-25 register are unchanged. Engineering instruments such as RDO, Watcher and the Claude tooling described here are not NEX faculties.

## Part A — What today's investigations teach (Build → Observe → Compare → Discover → Validate → Formalise → Automate)

### A1. Detecting a missing wire before it causes downstream failure

The evidence is G-77: a production wrapper lacked `transaction()`, every caller caught the `AttributeError`, and three consequences went silent.

Effective checks, all validated today:
1. **Surface parity at every substitution point.** Wherever a production slot is filled by a different object from the one tests use, pin the difference: wrapper versus `Writer` public methods. Today the only such slot is `writers["beliefs"]`.
2. **Production-factory tests.** Call the real factory (`build_world_model()`) with the production object rather than re-constructing its parts (the founder's `b2be201a`).
3. **Premise pins.** A characterization depends on a fact about boot, here that the wrapper is installed before the factory runs. Pin that fact too. Mutations M12/M13 survived until the pin existed.
4. **Swallowed-failure census.** `try/except Exception` around cross-component calls turns a missing wire into silence. Such sites are candidates for a "does the success branch ever run in production wiring?" probe.

### A2. Absent connection versus a connection carrying insufficient information

The distinction is call presence versus payload identity:
- **Discriminating input with an identical-output check:** two different URLs returning the same body produce identical tool blocks (#491). The wire exists; the identity does not cross it.
- **Absent edge:** a mutation that removes the call changes nothing downstream.
- **Insufficient edge:** distinguishable inputs yield indistinguishable downstream state.

Record both producer and consumer fields per edge, as in the E1–E10 census.

### A3. When a test verifies a helper but not the production path

Use the three-layer check: formatter or unit; real route with a deterministic model stub; trace and persistence.

The discriminator is a **wiring mutation**. Break the production construction (M11: the factory hands over a raw Writer; M12/M13: boot stops wrapping) and see whether the test notices. If it stays green, it verifies a helper.

Also check fixture conventions against the real caller's contract. Example: #503's first run failed because the direct extractor fixture lacked the reconciler's `Row` row factory.

### A4. Discovering shared-reader effects before a "local" change

Before a change, enumerate every reader of the field it alters.

The candidate G-77 fix would re-enable `decisive_contradiction()`. Following that one boundary further:
- its only caller, `_apply_synthesis()`, runs it on a tier-8 belief;
- `min(7, 8+2)` = 7, which un-retires the belief;
- tier 7 is read by Fountain pools, residue, self-narrative, sraddha, PipelineHooks and the edge generator.

Then run the candidate in a scratch worktree against both the full suite and the readers' own tests. Here the raw atomicity suite went 8/8 through the wrapper.

### A5. Mutation testing that shows protection, not just passing

1. Apply each mutation alone, then revert it. Never run a baseline concurrently in the same worktree: today's first baseline was contaminated that way.
2. Record a **kill matrix** (mutation → killed tests).
3. Require every test to have an **independent killer**, not only "the fix" (M1/M2).
4. Include **control mutations that must survive** (MB5), to show the tests are not over-broad.
5. Include **premise mutations** (M12/M13) and **wiring mutations** (M11).
6. An assertion that no mutation can kill is suspect. Example: #504's `result["violated"] == 0` cannot fail, because breaches are counted as `"breached"`.

### A6. Less repeated manual investigation, without automating assumptions

**Automate only re-derivable, evidence-producing checks:**
- surface census;
- boot-order pins;
- same-environment paired baseline versus untouched `origin/main`, compared per node;
- INDEX ↔ Claude-mirror byte identity;
- exact-head CI evidence capture;
- trial merges between stacked PRs.

**Keep interpretations as recorded hypotheses with falsifiers.** Examples:
- whether "reflect on" requires more than topical thought;
- whether ToolCaller precedence should let a URL win;
- whether external text should be framed as interior.

**Caution:** a lexical rule that passes its tests is not a validated semantic contract.

## Part B — Proposed NEX-specific Claude development environment (not installed)

Capability facts below follow the official Claude Code docs, read today:
- `code.claude.com/docs/en/{sub-agents,hooks,skills,memory,settings,github-actions}`;
- some details came from summarised passages and are marked UNCONFIRMED.

### B1. Persistent project instructions

**`CLAUDE.md` at the repository root:**
- Short, at most about 120 lines.
- Contents:
  - the governance hierarchy;
  - the Phase 0 / Gate 0 restrictions;
  - the frozen S-01–S-25 statement;
  - the evidence vocabulary;
  - the session-start checklist (manual §11);
  - the "never" list: no runtime/prompt/schema/flag changes without authority, no force-push, no merge, no pushing to another author's branch;
  - the INDEX ↔ mirror byte rule;
  - the stacked-PR convention.
- **Do not `@`-import `INDEX.md`** (3,456 lines). Imports load into every session and would crowd out the work. Point to it instead.

**Optional `.claude/rules/*.md` with `paths:` scoping**, e.g. a `theory_x/**` rule reminding that Mind Aspects interpret and do not gate.

### B2. Reusable skills (`.claude/skills/<name>/SKILL.md`, invocable as `/name` or by description)

| Skill | Purpose | Bundled helper |
|---|---|---|
| `causal-trace` | producer → adapter → consumer → persistence → effect, plus one boundary further; SRC/TEST/CI/RUNTIME labels | template only |
| `characterization-test` | real adapters on temporary stores; raw and production arms; positive and negative controls | template only |
| `mutation-matrix` | apply mutations singly, build the kill matrix, flag tests with no independent killer | generalised from today's scratch driver |
| `paired-baseline` | untouched `origin/main` worktree versus branch, same environment, JUnit compare; mind map run in a separate environment | script |
| `manual-sync` | supplement and section numbering, evidence labels, INDEX → mirror copy with a byte check | script |
| `exact-head-evidence` | fetch the workflow, conclusion and counts for a PR's exact head | MCP/GitHub calls |

### B3. Subagents (`.claude/agents/*.md`)

Frontmatter fields `name`, `description`, `tools`, `model` and `isolation: worktree` are documented.

| Agent | Tools | Use |
|---|---|---|
| `cartographer` | Read, Grep, Glob (read-only) | caller and reader enumeration; shared-reader census |
| `adversarial-reviewer` | read tools + Bash, `isolation: worktree` | independent re-run at the exact head; scratch mutations; never pushes |
| `doc-steward` | Read, Edit on docs only | supplement, INDEX and mirror consistency |

Constraints:
- Subagents run in their own context and return only a report, so briefs must name exact SHAs, paths and the question.
- Parallelism suits independent investigations, such as A/B/C today. Integration and every write to the repository stay with one coordinating session.

### B4. Hooks for deterministic safeguards (`.claude/settings.json`)

- **`PreToolUse` on `Edit|Write`:** deny edits to founder-designated frozen or governance paths. The exact list is UNKNOWN; the founder must supply it, and none are inferred. Denial uses `permissionDecision: "deny"` or exit code 2.
- **`PreToolUse` on `Bash`:** deny `git push --force*`, `git push * main`, `gh pr merge` and edits to `nex_keepalive.sh` flags.
- **`Stop`:** if `INDEX.md` changed in the working tree, require the Claude mirror to be byte-identical. An uncommitted-changes Stop hook already exists in this environment.
- Hook precedence across settings files is UNCONFIRMED in the fetched text. Verify it before relying on the order.

### B5. GitHub integration and evidence

- Keep using exact-head workflow evidence, recorded per PR as head, run id, counts and baseline/sandbox status.
- `anthropics/claude-code-action@v1` can run automated reviews on `pull_request` events. It needs an API-key or OAuth secret and repository permissions, so it is a founder decision. It is not needed for Phase 0.

### B6. Long-running and background work

- Full baselines run in the background, about 4–5 minutes locally.
- Never mutate the worktree a baseline is using.
- Use one worktree per PR head, plus a scratch worktree for candidate-fix experiments.
- Arm backstop check-ins only while waiting on CI. Today's worker restarts delayed delivery by about 3.5 h. All events were delivered on resumption.

### B7. Context management and continuity

- **Durable continuity lives in the repository:**
  - research notes;
  - `PHASE0_HANDOFF.md`;
  - INDEX and its mirror;
  - the backlog.
- **Session-local memory** is a convenience, not a record.
- **Each session starts from the manual §11 checklist:** fetch, exact heads, open PRs, CI.
- **Never assume an earlier branch or commit is current.** Today the founder had pushed to a Claude-owned PR (`b2be201a`) while the session was down.

### B8. Division of responsibilities between Claude and ChatGPT (roles, not identities)

The roles rotate per PR:
- **Author:** drafts the characterization and its research note.
- **Independent verifier:** re-runs at the exact head; adds controls and the mutation matrix; checks fixture independence and the shared readers.
- **Docs steward:** one docs channel (currently #476 → #502). Stacked PRs only; never edit another author's branch.

Observed strengths:
- Claude's local execution suits full-suite runs, mutation matrices and worktree isolation.
- Both systems produce useful independent readings.

Manual §12 already says AI consensus is not proof. Disagreements go to the founder with evidence.

### B9. Manual additions recommended

A supplement on multi-agent investigation, covering:
- the author/verifier/steward roles;
- the verification protocol: exact-head re-run, same-environment paired baseline, kill matrix with independent killers and controls;
- the conflict-avoidance rules: one docs channel, trial merges before integration, no edits to others' branches;
- background-work hygiene.

Carried in Supplement 64.

### B10. Prioritised implementation plan (each step founder-approved, none touches runtime)

1. **`CLAUDE.md`** (pointer + nevers), with the founder's list of frozen paths.
2. **`tools/mutation_matrix.py` and `tools/paired_baseline.py`.** Test infrastructure only, each with its own tests.
3. **Skills:** `causal-trace`, `characterization-test`, `manual-sync`, `exact-head-evidence`.
4. **Hooks:** frozen-path deny, force-push/merge deny, INDEX/mirror Stop check.
5. **Subagents:** `cartographer`, `adversarial-reviewer`, `doc-steward`.
6. **Optional:** GitHub Action review, which needs secrets and so a founder decision.
