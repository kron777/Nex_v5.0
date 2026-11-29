# Chat prompt-block slots: source-to-prompt matrix (#491, workstream 5)

**Snapshot:** `main` `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

**Scope:** source inspection of `gui/server.py::api_chat` and its slot producers.

**Boundary:**
- Mind Aspects interpret.
- The Tibetan map is descriptive only.
- Nothing in this table can gate, score, veto, validate or approve an operation.

**Assembly.** Every slot below is passed to `_assemble_chat_blocks()` (`gui/server.py:2478-2495`), which concatenates the texts. Under `NEX5_CHAT_WORKSPACE=1` it instead selects within a budget, keeping `compassion` and `compass` exempt. The launcher does not set that flag.

**Tracked launcher (`nex_keepalive.sh:214-230`):**
- Sets: `NEX5_COMPASS`, `NEX5_EQUANIMITY`, `NEX5_APRAMADA`, `NEX5_AFFECT_CARRY`, `NEX5_OPERATOR_MODEL`, `NEX5_OPERATOR_ANCHOR`, `NEX5_CHAT_MEMORY`.
- Does not set: `NEX5_COMPASSION`, `NEX5_VIRYA`, `NEX5_SRADDHA`, `NEX5_PRASRABDHI`, `NEX_TAG_FEEDBACK_ON`.

Live host values are UNKNOWN.

| Slot | Producer | Raw inputs read | Calls another faculty or helper | Output | Guard | Non-empty under the launcher? | Structured downstream consumer |
|---|---|---|---|---|---|---|---|
| operator | `format_for_meeting()` (`gui/server.py:2299-2309`) | operator model store | — | text | `NEX5_OPERATOR_MODEL` + admin | admin only | none |
| operator_anchor | inline constant (`:2318-2334`) | none | — | fixed text | `NEX5_OPERATOR_ANCHOR` + admin | admin only | none |
| compassion | `compassion.stance_for(message, conversations_writer)` (`stage_affect/compassion.py:288`) | sentence; **writes** its persisted level | own `_distress_read` | text | `NEX5_COMPASSION` + admin | **no** (flag unset) | none |
| compass | `compass.stance_for(message)` (`compass.py:168`) | sentence | **direct reads:** `compassion._distress_read`, `amoha_detector.detect`, `self_binding._cluster_reads` (6 detectors) | text | `NEX5_COMPASS` + admin | admin only | none |
| equanimity | `upekkha.stance_for(message)` (`upekkha.py:89`) | sentence; internal pull | `compassion.distress_salience`, raga and dvesa detectors (guard dependency) | text | `NEX5_EQUANIMITY` + admin | admin only | none |
| apramada | `apramada.stance_for(message)` (`apramada.py:106`) | sentence; momentum; open problems | `ProblemMemory.list_open` (shared substrate). **Not** the commitments ledger | text | `NEX5_APRAMADA` + admin | admin only | none |
| virya | `virya.stance_for()` (`virya.py:119`) | internal state only | **direct read:** `upekkha.equanimity_read("")` | text | `NEX5_VIRYA` + admin | **no** | none |
| sraddha | `sraddha.stance_for(message)` (`sraddha.py:117`) | sentence | — | text | `NEX5_SRADDHA` + admin | **no** | none |
| prasrabdhi | `prasrabdhi.stance_for()` (`prasrabdhi.py:75`) | internal state only | **shared helper:** `virya._hard_thread`, `_drift_fraction`; raga detector | text | `NEX5_PRASRABDHI` + admin | **no** | none |
| affect_carry | `affect_carry.stance_for(session_id, message, writer, reader)` (`affect_carry.py:227`) | session id, sentence; reads and **writes** per-session carry | `compassion.distress_salience` | text | `NEX5_AFFECT_CARRY` + admin | admin only | its own next-turn state |
| convo | `_recent_dialogue(readers, session_id, prompt)` (`gui/server.py:2341`) | stored dialogue + sentence | — | text | `NEX5_CHAT_MEMORY` + admin (`:372-378`) | admin only | none |
| spectrum | inline query (`:2126-2140`) | 6 `source='spectrum'` beliefs, `ORDER BY RANDOM()` | — | text | **ungated** | yes, whenever spectrum rows exist | none |
| tag | `tag_retrieval.format_prompt_block` + `tags_matching(prompt)` (`:2266-2291`) | tags + sentence | — | text | `NEX_TAG_FEEDBACK_ON` (note the non-`NEX5_` prefix) | **no** | none |

## Findings

1. **A non-admin chat turn under the tracked launcher reaches the model with at most one slot: `spectrum`.** Every faculty stance and every support slot except `spectrum` is admin-gated. Four faculty flags are not set by the launcher at all.
2. **`spectrum` is the only ungated slot, and it is non-deterministic.** `ORDER BY RANDOM() LIMIT 6` means two identical turns can carry different foundation text. Fixture tests of the full prompt must account for this.
3. **No slot's output is consumed as structured data by any other component.** Real faculty dependencies are same-turn *reads* of another faculty's helper or detector, recomputed on the same inputs. They are not hand-offs of another slot's output.
   - compass → compassion and detectors;
   - virya → upekkha;
   - prasrabdhi → virya helpers;
   - upekkha and affect_carry → compassion salience.

   Co-presence in one prompt is the only integration. That confirms the first report's B1 for this layer.
4. **Two slots write state as a side effect of being read:** compassion persists its level, and affect_carry persists its per-session carry. Assembling a prompt therefore mutates stores, which matters for any replay or determinism claim.
5. **`tag` uses `NEX_TAG_FEEDBACK_ON`, outside the `NEX5_*` namespace** that `nex_config.validate()` and the launcher census cover.

**Not established:** live admin frequency, host flag values, model uptake or behavioural effect.
