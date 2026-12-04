"""Both native observation producers share one serialized update."""
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from substrate import Reader, Writer
from tests.test_focus_loop import _open_problem_db
from theory_x.stage7_sustained.problem_memory import ProblemMemory
from theory_x.sustained.focus_loop import _append_observation


def test_problem_and_focus_appends_do_not_lose_concurrent_observations(tmp_path):
    path = tmp_path / "conversations.db"
    _open_problem_db(path)
    reader = Reader(path)
    writer = Writer(path, name="atomic-observation-test")
    try:
        pm = ProblemMemory(writer, reader)
        for round_index in range(10):
            gate = Barrier(2)

            def problem():
                gate.wait(timeout=5)
                return pm.observe(1, f"tagged {round_index}", source="problem_injection")

            def focus():
                gate.wait(timeout=5)
                return _append_observation(reader, writer, 1, f"focus {round_index}")

            with ThreadPoolExecutor(max_workers=2) as pool:
                p, f = pool.submit(problem), pool.submit(focus)
                assert p.result(timeout=10)
                assert f.result(timeout=10) in (2 * round_index + 1, 2 * round_index + 2)
        entries = json.loads(reader.read_one("SELECT observations FROM open_problems WHERE id=1")[0])
        assert len(entries) == 20
        assert {e["text"] for e in entries} == {
            f"{kind} {n}" for kind in ("tagged", "focus") for n in range(10)
        }
        assert sum(e.get("source") == "problem_injection" for e in entries) == 10
        assert not pm.observe(1, entries[-1]["text"], source="problem_injection")
        assert _append_observation(reader, writer, 1, entries[-1]["text"]) == 20
    finally:
        writer.close()
