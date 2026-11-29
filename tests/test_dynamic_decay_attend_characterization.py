"""Deterministic characterization of Bonsai decay-versus-attend interleaving.

The probe pauses decay after it has read the old focus value but before its
stale multiplication result is assigned. It then allows attendance to finish.
A reproduced lost increment is xfailed, not accepted as desired behavior.
"""
from __future__ import annotations

import threading
import time

import pytest

from theory_x.stage2_dynamic.bonsai import BonsaiTree, _DECAY_RATE, _RECENCY_PENALTY


def _join(*threads: threading.Thread) -> None:
    for thread in threads:
        thread.join(timeout=3)
    assert all(not thread.is_alive() for thread in threads), "probe thread did not finish"


def test_bonsai_decay_does_not_overwrite_a_concurrent_attendance():
    decay_read = threading.Event()
    resume_decay = threading.Event()
    attend_started = threading.Event()
    attend_done = threading.Event()
    errors = []

    class PausingFloat(float):
        def __mul__(self, other):
            decay_read.set()
            if not resume_decay.wait(3):
                raise TimeoutError("test did not resume decay multiplication")
            return float(self) * other

    tree = BonsaiTree()
    node = tree.add_branch("decay_attend_probe", curiosity_weight=1.0)
    node.focus_num = PausingFloat(0.5)
    node.last_attended_at = time.time()
    stale_decay_value = 0.5 * (1.0 - _DECAY_RATE - _RECENCY_PENALTY)
    attendance_results = []
    attendance_focus = []

    def decay():
        try:
            tree.decay_pass()
        except Exception as exc:
            errors.append(exc)

    decay_thread = threading.Thread(target=decay)
    decay_thread.start()
    assert decay_read.wait(2), "decay did not reach the focus read/write seam"

    def attend():
        attend_started.set()
        try:
            attendance_results.append(tree.attend("decay_attend_probe", 1.0))
            attendance_focus.append(node.focus_num)
        except Exception as exc:
            errors.append(exc)
        finally:
            attend_done.set()

    attend_thread = threading.Thread(target=attend)
    attend_thread.start()
    assert attend_started.wait(2), "attendance thread did not start"
    attend_completed_before_decay_write = attend_done.wait(1)

    resume_decay.set()
    _join(decay_thread, attend_thread)
    assert not errors, errors
    assert attendance_results == [node], "attendance did not update the intended branch"
    assert attendance_focus and attendance_focus[0] > 0.5, (
        "attendance must demonstrably increment focus before decay resumes"
    )

    if (
        attend_completed_before_decay_write
        and node.focus_num <= stale_decay_value + 1e-9
    ):
        pytest.xfail(
            "reproduced: stale decay assignment overwrites a completed attendance increment"
        )

    assert node.focus_num > stale_decay_value, (
        "a concurrent attendance must not be erased by a stale decay write"
    )
