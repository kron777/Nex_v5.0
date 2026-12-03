"""The living self-report must not describe future-dated observations as present."""
import time
from unittest.mock import patch

from tests.test_fountain import _make_env, _cleanup


def test_living_narrative_excludes_future_evidence_until_observed():
    from theory_x.stage_tom import self_narrative as sn
    from theory_x.stage_tom.self_model_aggregator import aggregate_self_model
    from substrate import db_paths

    writers, readers, tmp = _make_env()
    try:
        now = int(time.time())
        p = db_paths()
        bw, dw = writers["beliefs"], writers["dynamic"]

        def belief(content, ts, source, tier):
            bw.write("INSERT INTO beliefs (content,tier,confidence,created_at,source,branch_id,locked) "
                     "VALUES (?,?,0.6,?,?,'systems',0)", (content, tier, ts, source))

        dw.write("INSERT INTO fountain_events (ts,thought,readiness,hot_branch) VALUES (?,?,0.8,?)",
                 (now - 10, "Present report of calibration confirms that the encoder is responsive", "systems"))
        dw.write("INSERT INTO fountain_events (ts,thought,readiness,hot_branch) VALUES (?,?,0.8,?)",
                 (now + 10, "Future report of optics must not shape this present cognitive account", "optics"))
        belief("Present consolidated calibration insight", now - 10, "fountain_insight", 6)
        belief("Future consolidated optics insight", now + 10, "fountain_insight", 6)
        for i in range(4):
            belief("engaged the world directly (branch: systems) observed " + str(i),
                   now - i - 10, "hot_observer", 3)
        belief("defaulted to the attending-template (branch: optics) FUTURE_HOT",
               now + 10, "hot_observer", 3)
        with patch.object(sn.time, "time", return_value=now):
            narrative = sn.build_narrative(str(p["dynamic"]), str(p["beliefs"]))
        assert narrative
        assert "Present report" in narrative and "Present consolidated" in narrative
        assert "Future report" not in narrative and "Future consolidated" not in narrative
        assert "FUTURE_HOT" not in narrative and "optics" not in narrative
        assert "What I know about my own patterns:" not in narrative
        assert aggregate_self_model(str(p["beliefs"]), now=now) is None
        with patch.object(sn.time, "time", return_value=now + 10):
            later = sn.build_narrative(str(p["dynamic"]), str(p["beliefs"]))
        assert "FUTURE_HOT" in later and "Future report" in later
        assert "across 5 self-observations" in later
    finally:
        _cleanup(writers, tmp)
