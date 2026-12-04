import json

import pytest

from theory_x.world_bridge import selector as wb


@pytest.fixture
def parse():
    sel = wb.WorldBridgeSelector("/dev/null", "/dev/null")
    return lambda data, stream="news.test": sel._parse_payload(stream, json.dumps(data))


def test_body_only_uses_readable_text_and_honours_cap(parse):
    text = "Only a body is supplied " * 20
    result = parse({"summary": text})
    assert result.startswith("[news] Only a body")
    assert len(result.removeprefix("[news] ")) == wb.BODY_MAX_CHARS


def test_single_line_title_survives_receipt_matching(parse):
    assert parse({"title": "<b>One</b> &amp;\n Two"}) == "[news] One & Two"


def test_fallback_to_next_useful_field(parse):
    assert parse({"title": "Wave", "summary": "tiny", "description": "A new reading was reported."}) == (
        "[news] Wave — A new reading was reported.")
    assert not parse({"title": " ", "description": ""})


@pytest.mark.parametrize("stream", sorted(wb.QUALITATIVE_INTERNAL_STREAMS))
def test_wrong_internal_shape_cannot_abort_batch(parse, stream):
    assert parse([1, 2], stream) == ""


def test_invalid_metrics_do_not_fabricate_state(parse):
    assert not parse({}, "internal.interoception")
    assert not parse({"sense_adapter_count": 2, "sense_global_running": "false"}, "internal.meta_awareness")
    assert parse({"total_beliefs": 8, "locked_beliefs": 2, "tier_counts": [1], "beliefs_since_last_poll": "bad"},
                 "internal.interoception") == "[substrate] 8 beliefs held, 2 locked"
