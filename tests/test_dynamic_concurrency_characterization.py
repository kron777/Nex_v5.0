"""Deterministic characterization of shared Stage-2 mutation interleavings.

These tests force source-traced interleavings with Events. A reproduced lost
update is reported as xfail rather than being accepted as desired behavior;
when a future ownership/synchronization fix closes it, the same test passes.
"""
from __future__ import annotations

import threading
import time

import pytest

from theory_x.stage2_dynamic.bonsai import BonsaiTree
from theory_x.stage2_dynamic.membrane import Membrane


def _join(*threads: threading.Thread) -> None:
    for thread in threads:
        thread.join(timeout=3)
    assert all(not thread.is_alive() for thread in threads), "probe thread did not finish"


def _pausing_list(entries, captured: threading.Event, resume: threading.Event):
    class PausingList(list):
        def __iter__(self):
            snapshot = tuple(list.__iter__(self))
            if not snapshot:
                return
            yield snapshot[0]
            captured.set()
            if not resume.wait(3):
                raise TimeoutError("test did not resume accumulator iteration")
            yield from snapshot[1:]

    return PausingList(entries)


def _start_append(membrane, started, done):
    def append():
        started.set()
        membrane.add_to_accumulator("concurrent", "probe", 1.0)
        done.set()

    thread = threading.Thread(target=append)
    thread.start()
    assert started.wait(2), "append thread did not start"
    return thread


def test_bonsai_prune_does_not_delete_branch_after_attend_wins_the_race():
    delete_entered = threading.Event()
    resume_delete = threading.Event()
    attend_started = threading.Event()
    attend_done = threading.Event()
    result = {}

    class PausingDict(dict):
        def __delitem__(self, key):
            delete_entered.set()
            if not resume_delete.wait(3):
                raise TimeoutError("test did not resume prune deletion")
            super().__delitem__(key)

    tree = BonsaiTree()
    node = tree.add_branch("race_probe", curiosity_weight=1.0)
    node.focus_num = 0.0
    node.prune_counter = 5
    tree._nodes = PausingDict(tree._nodes)

    prune_thread = threading.Thread(target=tree.prune_pass)
    prune_thread.start()
    assert delete_entered.wait(2), "prune did not reach the check-to-delete seam"

    def attend():
        attend_started.set()
        result["node"] = tree.attend("race_probe", 1.0)
        attend_done.set()

    attend_thread = threading.Thread(target=attend)
    attend_thread.start()
    assert attend_started.wait(2), "attendance thread did not start"
    attend_completed_before_delete = attend_done.wait(1)
    resume_delete.set()
    _join(prune_thread, attend_thread)

    if (
        attend_completed_before_delete
        and result.get("node") is not None
        and tree.get("race_probe") is None
    ):
        pytest.xfail("reproduced: prune deletes a branch after concurrent attend succeeded")

    assert not (
        result.get("node") is not None and tree.get("race_probe") is None
    ), "successful attendance must not be followed by deletion from the stale prune decision"


def test_membrane_decay_does_not_drop_concurrent_append():
    captured = threading.Event()
    resume = threading.Event()
    append_started = threading.Event()
    append_done = threading.Event()
    errors = []

    membrane = Membrane()
    membrane.add_to_accumulator("initial", "probe", 1.0)
    membrane._accumulator = _pausing_list(membrane._accumulator, captured, resume)

    def decay():
        try:
            membrane.decay_accumulator()
        except Exception as exc:
            errors.append(exc)

    decay_thread = threading.Thread(target=decay)
    decay_thread.start()
    assert captured.wait(2), "decay did not reach its iteration seam"
    append_thread = _start_append(membrane, append_started, append_done)
    append_done.wait(1)
    resume.set()
    _join(decay_thread, append_thread)
    assert not errors, errors

    retained = any(e["branch_id"] == "concurrent" for e in membrane._accumulator)
    if not retained and append_done.is_set():
        pytest.xfail("reproduced: decay replaces the accumulator and loses a concurrent append")
    assert retained, "accepted accumulator entry disappeared during decay"


def test_membrane_flush_does_not_drop_concurrent_append():
    captured = threading.Event()
    resume = threading.Event()
    append_started = threading.Event()
    append_done = threading.Event()
    errors = []
    flushed = {}

    membrane = Membrane()
    membrane.add_to_accumulator("initial", "probe", 5.1)
    membrane._accumulator = _pausing_list(membrane._accumulator, captured, resume)

    def flush():
        try:
            flushed["entries"] = membrane.flush_accumulator()
        except Exception as exc:
            errors.append(exc)

    flush_thread = threading.Thread(target=flush)
    flush_thread.start()
    assert captured.wait(2), "flush did not reach its list-copy seam"
    append_thread = _start_append(membrane, append_started, append_done)
    append_done.wait(1)
    resume.set()
    _join(flush_thread, append_thread)
    assert not errors, errors

    in_batch = any(e["branch_id"] == "concurrent" for e in flushed.get("entries", []))
    retained = any(e["branch_id"] == "concurrent" for e in membrane._accumulator)
    if not in_batch and not retained and append_done.is_set():
        pytest.xfail("reproduced: flush resets a concurrent append without returning it")
    assert in_batch or retained, (
        "accepted accumulator entry must be returned by flush or remain pending"
    )


def test_bonsai_decay_does_not_overwrite_concurrent_attend():
    setter_entered = threading.Event()
    resume_decay = threading.Event()
    attend_started = threading.Event()
    attend_done = threading.Event()
    result = {}

    class PausingNode:
        def __init__(self):
            self._focus_num = 0.5
            self.pause_decay_write = True
            self.branch_id = "decay_probe"
            self.curiosity_weight = 1.0
            self.texture_num = 0.5
            self.last_attended_at = time.time()
            self.prune_counter = 0
            self.is_seed = False
            self.parent_id = None

        @property
        def focus_num(self):
            return self._focus_num

        @focus_num.setter
        def focus_num(self, value):
            if (
                threading.current_thread().name == "bonsai-decay"
                and self.pause_decay_write
            ):
                self.pause_decay_write = False
                setter_entered.set()
                if not resume_decay.wait(3):
                    raise TimeoutError("test did not resume Bonsai decay write")
            self._focus_num = value

    tree = BonsaiTree()
    node = PausingNode()
    tree._nodes = {"decay_probe": node}

    decay_thread = threading.Thread(target=tree.decay_pass, name="bonsai-decay")
    decay_thread.start()
    assert setter_entered.wait(2), "decay did not reach its focus write seam"

    def attend():
        attend_started.set()
        result["node"] = tree.attend("decay_probe", 1.0)
        result["focus_after_attend"] = node.focus_num
        attend_done.set()

    attend_thread = threading.Thread(target=attend)
    attend_thread.start()
    assert attend_started.wait(2), "attendance thread did not start"
    attend_completed_before_decay_write = attend_done.wait(1)
    resume_decay.set()
    _join(decay_thread, attend_thread)

    if (
        attend_completed_before_decay_write
        and result.get("node") is not None
        and node.focus_num < result["focus_after_attend"]
    ):
        pytest.xfail(
            "reproduced: stale decay write overwrites a concurrent attention increment"
        )

    assert node.focus_num >= result.get("focus_after_attend", 0.0), (
        "decay must not overwrite a newer successful attendance"
    )
