"""Characterize two readers of one surprise signal with different eligibility (#491 WS6).

PredictiveSubstrate writes `surprise_events`. Two production consumers read it:

- theory_x/stage_prediction/surprise_weighting.confidence_for_fire(), called by
  the crystallizer under NEX5_SURPRISE_WEIGHT (source default "1"), sets the
  confidence of a newly crystallized Fountain belief from the LATEST row in the
  past 60 s. It does not filter `surprise_flag` or prediction type.
- AffectState._background_tick() bumps arousal only from rows with
  `surprise_flag = 1`.

Pinned here on isolated temporary databases with both real readers:
1. A producer-consistent moderate score (0.3, surprise_flag=0) raises
   confidence_for_fire() above its 0.70 base, but leaves AffectState arousal at
   the no-surprise level.
2. Positive control: a producer-consistent high score (0.9, both flags=1)
   raises both confidence and arousal.

This records that one stored signal carries two different eligibility
contracts; it does not say which is intended. No runtime code is changed.
"""
from __future__ import annotations

import os
import time


def _env(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True)
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    return writers, readers, paths


def _arousal_after_tick(writers, readers):
    from theory_x.stage_affect.affect_state import AffectState
    affect = AffectState(writers["conversations"], readers["conversations"],
                         readers["beliefs"], dynamic_reader=readers["dynamic"])
    affect._background_tick()
    return affect.state()["arousal"]


def _run(tmp_path, monkeypatch, *, flag):
    """One fresh store and one AffectState tick per condition (flag=None: no row)."""
    writers, readers, paths = _env(tmp_path, monkeypatch)
    try:
        from theory_x.stage_prediction.surprise_weighting import confidence_for_fire
        if flag is not None:
            # Match PredictiveSubstrate._verify(): flag thresholds are derived
            # from score (>0.5 and >0.8), so do not create impossible rows.
            score = 0.3 if flag == 0 else 0.9
            big_surprise = int(score > 0.8)
            writers["dynamic"].write(
                "INSERT INTO surprise_events (triggered_at, prediction_id, "
                "prediction_type, surprise_score, surprise_flag, big_surprise) "
                "VALUES (?, 1, 'internal_belief', ?, ?, ?)",
                (time.time(), score, flag, big_surprise))
        conf, score = confidence_for_fire(str(paths["dynamic"]))
        return {"conf": conf, "score": score,
                "arousal": _arousal_after_tick(writers, readers)}
    finally:
        for writer in writers.values():
            writer.close()


def test_moderate_unflagged_surprise_weights_confidence_but_not_arousal(tmp_path, monkeypatch):
    none = _run(tmp_path / "none", monkeypatch, flag=None)
    unflagged = _run(tmp_path / "unflagged", monkeypatch, flag=0)
    assert (none["conf"], none["score"]) == (0.70, 0.0)
    assert unflagged["score"] == 0.3
    assert abs(unflagged["conf"] - (0.70 + 0.22 * 0.3)) < 1e-9
    assert unflagged["arousal"] == none["arousal"]


def test_large_flagged_surprise_raises_confidence_and_arousal(tmp_path, monkeypatch):
    none = _run(tmp_path / "none", monkeypatch, flag=None)
    flagged = _run(tmp_path / "flagged", monkeypatch, flag=1)
    assert flagged["score"] == 0.9
    assert abs(flagged["conf"] - (0.70 + 0.22 * 0.9)) < 1e-9
    assert flagged["arousal"] > none["arousal"]
