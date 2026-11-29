# NEX faculty dependency semantics — shared helpers versus output-to-output wires
29 November 2026

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.
**Modules inspected:** `theory_x/stage_affect/compassion.py`, `compass.py`, `upekkha.py`, `virya.py`, `prasrabdhi.py`, active faculty assembly in `gui/server.py), and tests `test_compassion.py`, `test_compass.py`, `test_compass_detector_reach.py`.
**Disposition:** source-only; no test run, runtime change, feature flag or host-state observation.

## 1. Research question

A faculty map can draw an arrow between two aspects. That arrow can mean several different things:
- one faculty passes its computed output/state to another;
- one faculty calls a shared helper owned by another module;
- two faculties independently read the same substrate;
- one faculty reads the other's persisted state;
- one faculty merely appears earlier in prompt assembly.

Those are not interchangeable forms of coupling. This check follows the actual values and call signatures.

## 2. Compassion and Compass: shared read function, not persisted-level handoff

`compassion.stance_for(message, conversations_writer)` calls `_distress_read(message)`, then advances/persists the compassion level via `_advance_level(...)`, and formats a care stance.

`compass.weigh(message)` independently imports the same private `compassion._distress_read` function and calls it for a non-persisting `care`/register read. It does not read `compassion_state`, does not call `compassion.stance_for()`, and does not consume the formatted compassion block. It separately obtains moral weight, amoha clarity and current affliction-cluster reads. The compass only emits a stance when at least one non-care dimension is live; care alone is deliberately silent because the care stance belongs to Compassion.

The route calls the two composers independently under separate route gates: `NEX5_COMPASSION=1` plus admin for Compassion, and `NEX5_COMPASS=1` plus admin for Compass. Therefore Compass can make its own distress/care read even when the Compassion prompt block is not generated (for example, the Compassion flag is off but the Compass flag is on). The shared semantic read is an internal helper dependency, not a dependency on Compassion's persisted output or prompt string.

Existing tests confirm useful parts of this distinction: Compassion tests cover its own semantic read, persistence and route gating; Compass tests include care-only silence, moral-weight activation and `test_does_not_mutate_compassion_level`. The latter is especially important: it prevents a pure Compass read from advancing Compassion's persisted level.

## 2A. Compass reaches detectors whose own prompt surfaces are off

The additional test `tests/test_compass_detector_reach.py` explicitly characterizes this route. With `NEX5_AMOHA`, `NEX5_AFFLICTIONS` and `NEX5_COMPASSION` unset, `compass.weigh()` still calls the rāga, dveṣa, māna, avidyā, moha and amoha detectors. A high māna read reaches the Compass stance, while the detectors' own prompt surfaces (`amoha_detector.format_for_prompt()` and `self_binding.afflictions_for_prompt()`) remain silent because their own flags are off.

The test's docstring records this as deliberate: earlier commits disarmed the standalone prompt surfaces, while Compass keeps reading the detectors directly. The correct coupling label is **SHARED SUBSTRATE / INTERNAL DETECTOR REACH**, not output handoff. A detector's prompt flag controls its own prompt composer; it does not necessarily control every internal reader of that detector. This is a clear reason to trace both the state-reading function and the prompt-formatting function separately.

## 3. Equanimity: an independent compassion guard

`upekkha.equanimity_read(message)` independently reads internal rāga/dveṣa levels and calls `compassion.distress_salience(message)`. If the current message crosses the karuṇā guard, equanimity returns grade `none`, even when an internal pull is hot. Its `stance_for(message)` first checks the route's own flag, then formats a prompt-only cue for a live grade.

This is a non-suppression relationship: Upekkha checks whether compassionate care is warranted before offering steadiness. It does not consume the persisted Compassion level or the Compassion stance text. Both are independently derived from the current human sentence and current internal state.

### Guard failure semantics and the empty-message Vīrya check

Two call-contract details should remain explicit:

- Upekkha's `_karuna_live(message)` calls `compassion.distress_salience(message)`, but catches any exception and returns `False`. If internal rāga/dveṣa is hot while the distress read fails, Upekkha can still return a LIGHT/FULL grade and format a steadying prompt cue. This is a deliberate fail-open behaviour in the source comments (“do not block the guard's job on an embeddings error”), not evidence that the distress guard is an action-safety control. No dedicated Upekkha exception-path test was located in the bounded test-tree inventory.
- Vīrya's default `virya_read()` calls `equanimity_read("")` when the caller does not pass a grade. That preserves the internal rāga/dveṣa yield condition but does not apply the current human sentence's karuṇā check. The GUI separately calls `upekkha.stance_for(prompt)` with the actual prompt; Vīrya's internal yield is a different read. The module docstring describes yielding only when Upekkha is FULL, so the empty message may be intentional for this internal effort modulation. Do not change it without deciding whether the current-message care guard is intended to govern effort as well as the separate Upekkha cue.

## 4. Vīrya and Praśrabdhi: shared focus/drift helpers, not stance transfer

`virya_read(upekkha_grade=None)` obtains the current hard thread and drift fraction. When no grade is passed, it calls `upekkha.equanimity_read("")`—an empty message. Thus this internal yield check reads rāga/dveṣa grade without the current human sentence's compassion guard. It yields only when the grade is `full`, not merely `light`. This differs from the route's separate `upekkha.stance_for(prompt)`, which applies the current-message karuṇā guard.

`prasrabdhi._off_focus()` imports `virya._hard_thread` and `virya._drift_fraction` directly. `prasrabdhi_read()` uses these shared focus/drift helpers to decide whether circling is aimless or legitimately on the hard focus. It does not call `virya_read()`, does not receive `virya.stance_for()` output, and does not read a persisted Vīrya state. The two faculties share an underlying focus/drift calculation but produce their own separate prompt cues.

Both are separately invoked in the GUI route under their own environment flags and the admin-session predicate. Their outputs are then separate named blocks in the final ordered faculty list.

## 5. Test inventory and limits

- `tests/test_compassion.py` covers semantic separation, state rise/decay, persistence, fail-safe behaviour, tiered stance and several chat flag/admin route cases.
- `tests/test_compass.py` covers care-only silence, moral-weight activation, clarity/distortion dimensions, held-open wording and non-mutation of Compassion level.
- `tests/test_compass_detector_reach.py` covers detector reach and its own flag/prompt gating.
- The recursive test-tree inventory at this snapshot did not show dedicated files named `test_upekkha.py`, `test_virya.py` or `test_prasrabdhi.py`. This is a filename inventory, not proof that no incidental coverage exists elsewhere. No exact route-level pairwise test was run or located in this bounded pass for their current-message cross-effects.

## 6. The method correction

Do not write a generic arrow “A → B” without identifying the coupling kind. Use one of:
- **OUTPUT HANDOFF:** B receives A's returned value/state/persisted record.
- **SHARED HELPER:** A and B independently call the same function.
- **SHARED SUBSTRATE:** A and B independently read the same database/state source.
- **GUARD DEPENDENCY:** B checks a separate condition to preserve/suppress its own output.
- **PROMPT CO-PRESENCE:** both blocks are assembled together; no internal transfer is implied.

This precision prevents mistaken claims of shared state, avoids duplicate data wires, and identifies the correct test seam. It also prevents a faculty-to-faculty relation from being mistaken for a hierarchy of control. Each of these faculties contributes interpretation/prompt posture only; none receives action approval or execution authority.

## 7. Next bounded study

Continue the faculty census using the coupling taxonomy above. For each pair, trace the exact imported symbol, arguments (including empty/default arguments), state reads/writes, route flags, output text, and the final prompt destination. Prioritise pairs with separate flags but shared helper reads, as those can remain active independently. Add tests only when a contract or uncharacterized interaction is demonstrated and Gate 0 permits it; no ablation or behavioural experiment is authorized by this note.
