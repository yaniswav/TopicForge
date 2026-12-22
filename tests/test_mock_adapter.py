"""Tests for `topicforge.adapters.ros2_mock.MockAdapter`."""

from __future__ import annotations

import pytest

from topicforge.adapters.base import AdapterError
from topicforge.adapters.ros2_mock import MockAdapter
from topicforge.models import TopicListItem


def test_is_available_always_true() -> None:
    assert MockAdapter().is_available() is True


def test_effective_mode_is_mock() -> None:
    assert MockAdapter().effective_mode == "mock"


def test_list_topics_includes_known_fixtures(mock_adapter: MockAdapter) -> None:
    topics = mock_adapter.list_topics()
    names = {t.name for t in topics}
    assert {"/cmd_vel", "/odom", "/scan", "/tf", "/camera/image_raw"} <= names
    # The listing items carry no QoS and no mode: the envelope has the mode.
    assert all(
        set(t.model_dump()) == set(TopicListItem.model_fields) - {"counts_unknown"} for t in topics
    )


def test_get_topic_info_returns_known_type(mock_adapter: MockAdapter) -> None:
    info = mock_adapter.get_topic_info("/cmd_vel")
    assert info.message_type == "geometry_msgs/msg/Twist"
    assert info.publisher_count == 1
    assert info.mode_effective == "mock"


def test_get_topic_info_unknown_raises(mock_adapter: MockAdapter) -> None:
    with pytest.raises(AdapterError, match="Unknown topic"):
        mock_adapter.get_topic_info("/nope")


def test_sample_messages_returns_up_to_count(mock_adapter: MockAdapter) -> None:
    result = mock_adapter.sample_messages("/cmd_vel", 3)
    samples = result.samples
    assert result.count == 3 and result.mode_effective == "mock"
    assert len(samples) == 3
    assert all(s.topic == "/cmd_vel" for s in samples)
    assert all(s.message_type == "geometry_msgs/msg/Twist" for s in samples)


def test_sample_messages_count_zero(mock_adapter: MockAdapter) -> None:
    assert mock_adapter.sample_messages("/cmd_vel", 0).samples == []


def test_sample_messages_negative_count_raises(mock_adapter: MockAdapter) -> None:
    with pytest.raises(AdapterError):
        mock_adapter.sample_messages("/cmd_vel", -1)


def test_sample_messages_unknown_topic_raises(mock_adapter: MockAdapter) -> None:
    with pytest.raises(AdapterError):
        mock_adapter.sample_messages("/nope", 3)


def test_analyze_bag_returns_fixture_with_path(mock_adapter: MockAdapter) -> None:
    result = mock_adapter.analyze_bag("/tmp/demo.mcap")
    assert result.path == "/tmp/demo.mcap"
    assert result.duration_s > 0
    assert result.message_count > 0
    assert any(t.name == "/cmd_vel" for t in result.topics)
    assert result.anomalies  # mock fixture intentionally includes some
    assert result.mode_effective == "mock"


@pytest.mark.parametrize(
    "good_path",
    [
        "/tmp/demo.mcap",
        "/tmp/recording.db3",
        "/tmp/legacy.bag",
        "C:\\demos\\run.MCAP",  # extension match is case-insensitive
        "/tmp/rosbag2_2026_05_12",  # extensionless: assumed to be a directory
    ],
)
def test_analyze_bag_accepts_known_bag_paths(mock_adapter: MockAdapter, good_path: str) -> None:
    result = mock_adapter.analyze_bag(good_path)
    assert result.path == good_path


@pytest.mark.parametrize(
    "bad_path",
    [
        "/tmp/notes.txt",
        "/tmp/recording.json",
        "/tmp/random.unknown",
        "/tmp/demo.py",
    ],
)
def test_analyze_bag_rejects_non_bag_extension(mock_adapter: MockAdapter, bad_path: str) -> None:
    with pytest.raises(AdapterError, match="does not look like a ROS2 bag"):
        mock_adapter.analyze_bag(bad_path)


def test_headerless_mock_samples_match_the_live_shape(mock_adapter: MockAdapter) -> None:
    for sample in mock_adapter.sample_messages("/cmd_vel", 5).samples:
        assert sample.timestamp_ns == 0 and sample.stamp_source == "none"
    for sample in mock_adapter.sample_messages("/tf", 5).samples:
        assert sample.stamp_source == "payload" and sample.timestamp_ns > 0
    for sample in mock_adapter.sample_messages("/odom", 5).samples:
        assert sample.stamp_source == "header" and sample.timestamp_ns > 0


def test_mock_arrays_are_cut_like_live_and_summarized_on_the_whole_message(
    mock_adapter: MockAdapter,
) -> None:
    scan = mock_adapter.sample_messages("/scan", 1).samples[0]
    assert len(scan.payload["ranges"]) == 128
    assert scan.payload["_truncated_fields"] == ["ranges"]
    assert scan.summary is not None and scan.summary.beam_count == 720
    whole = mock_adapter.sample_messages("/scan", 1, max_array_length=None).samples[0]
    assert len(whole.payload["ranges"]) == 720 and "_truncated_fields" not in whole.payload


def test_mock_arrays_summary_only_uses_the_live_text_format(mock_adapter: MockAdapter) -> None:
    scan = mock_adapter.sample_messages("/scan", 1, arrays_summary_only=True).samples[0]
    image = mock_adapter.sample_messages("/camera/image_raw", 1).samples[0]
    assert scan.payload["ranges"] == "<sequence type: float, length: 720>"
    assert scan.summary is None
    assert image.payload["data"] == "<sequence type: uint8, length: 921600>"
    assert image.summary is not None and image.summary.data_length == 921600


def test_mock_scan_summary_and_rate_match_the_scenario(mock_adapter: MockAdapter) -> None:
    result = mock_adapter.sample_messages("/scan", 5)
    summary = result.samples[0].summary
    assert summary is not None and summary.summary_type == "laser_scan"
    # The front wall is 3.0 m away; the sector minimum is at its -45 degree edge (right wall).
    assert summary.sectors.front.closest.range == pytest.approx(1.5 / 0.7071, abs=0.01)
    assert summary.closest_obstacle.range == pytest.approx(1.5, abs=0.01)
    assert summary.sectors.right.closest.range == pytest.approx(1.5, abs=0.01)
    assert summary.sectors.left.closest.range == pytest.approx(2.0, abs=0.01)
    assert summary.sectors.rear.closest.range == pytest.approx(1.5 / 0.7071, abs=0.03)
    assert summary.inf_count > 0
    assert result.rate is not None
    assert result.rate.verdict == "stable"
    assert result.rate.observed_frequency_hz == pytest.approx(10.0)


# ---------------------- fixture-coherence regression -----------------------
# These tests catch the "added a topic to MOCK_TOPICS but forgot to add
# samples" (or vice-versa) drift documented in `.claude/skills/topicforge/
# update-mock-fixtures/SKILL.md`.


def test_every_mock_topic_has_at_least_one_sample() -> None:
    from topicforge.adapters.ros2_mock import fixtures

    for topic in fixtures.MOCK_TOPICS:
        samples = fixtures.mock_samples_for(topic.name, count=100)
        assert samples, (
            f"Mock topic {topic.name!r} has no entry in `_MOCK_SAMPLES`. "
            "Either add samples or drop the topic from MOCK_TOPICS."
        )
        assert all(s.topic == topic.name for s in samples), (
            f"Sample.topic must match MOCK_TOPICS entry for {topic.name!r}"
        )
        assert all(s.message_type == topic.message_type for s in samples), (
            f"Sample.message_type must match MOCK_TOPICS for {topic.name!r}"
        )


def test_no_orphan_mock_samples() -> None:
    from topicforge.adapters.ros2_mock import fixtures

    known_names = {t.name for t in fixtures.MOCK_TOPICS}
    for sample_topic in fixtures._MOCK_SAMPLES:
        assert sample_topic in known_names, (
            f"`_MOCK_SAMPLES[{sample_topic!r}]` has no matching MOCK_TOPICS "
            "entry. Either add the topic to MOCK_TOPICS or drop the samples."
        )


# ---------------------------------------------------------------------------
# Lifecycle fields + participant_events
# ---------------------------------------------------------------------------


def test_list_participants_carries_lifecycle_fields(mock_adapter: MockAdapter) -> None:
    participants = mock_adapter.list_participants()
    assert participants  # fixture is non-empty
    for p in participants:
        assert p.first_seen_ns is not None and p.first_seen_ns > 0
        assert p.last_seen_ns is not None and p.last_seen_ns >= p.first_seen_ns
        assert p.status == "active"
        assert p.seen_count >= 1


def test_participant_events_default_window_returns_all_mock_events(
    mock_adapter: MockAdapter,
) -> None:
    events = mock_adapter.participant_events(domain_id=0, lookback_s=300)
    assert len(events) == 4
    assert all(e.event_type == "discovered" for e in events)
    assert all(e.domain_id == 0 for e in events)
    # Newest first by timestamp.
    timestamps = [e.timestamp_ns for e in events]
    assert timestamps == sorted(timestamps, reverse=True)


def test_participant_events_short_lookback_filters_old_events(
    mock_adapter: MockAdapter,
) -> None:
    # Mock anchor is `now = base + 120s`. A 60s lookback drops events
    # older than `now - 60s = base + 60s`: the fixture only places
    # discovery events at base..base+15s, so all four drop out.
    events = mock_adapter.participant_events(domain_id=0, lookback_s=60)
    assert events == []


def test_participant_events_unknown_domain_returns_empty(mock_adapter: MockAdapter) -> None:
    events = mock_adapter.participant_events(domain_id=42, lookback_s=300)
    assert events == []


def test_participant_events_invalid_domain_raises(mock_adapter: MockAdapter) -> None:
    with pytest.raises(AdapterError, match="domain_id"):
        mock_adapter.participant_events(domain_id=-1, lookback_s=300)
    with pytest.raises(AdapterError, match="domain_id"):
        mock_adapter.participant_events(domain_id=233, lookback_s=300)


def test_participant_events_invalid_lookback_raises(mock_adapter: MockAdapter) -> None:
    with pytest.raises(AdapterError, match="lookback_s"):
        mock_adapter.participant_events(domain_id=0, lookback_s=0)
    with pytest.raises(AdapterError, match="lookback_s"):
        mock_adapter.participant_events(domain_id=0, lookback_s=86401)


# ---------------------------------------------------------------------------
# peek_dds_samples on user-defined topics
# ---------------------------------------------------------------------------


def test_peek_dds_samples_user_topic_full_decode(mock_adapter: MockAdapter) -> None:
    result = mock_adapter.peek_dds_samples("/dds/topicforge/example", count=3)
    assert result.count == 3
    for sample in result.samples:
        assert sample.payload["_decode_status"] == "full"
        # Decoded IDL fields are at the top level of the payload.
        assert "seq" in sample.payload
        assert "status" in sample.payload
        assert "battery_pct" in sample.payload
        # `full` status never carries raw bytes.
        assert "_raw_bytes_hex" not in sample.payload


def test_peek_dds_samples_user_topic_raw_fallback(mock_adapter: MockAdapter) -> None:
    result = mock_adapter.peek_dds_samples("/dds/topicforge/opaque", count=5)
    assert result.count == 1  # fixture only emits one sample
    sample = result.samples[0]
    assert sample.payload["_decode_status"] == "raw"
    assert "_decode_note" in sample.payload
    # Raw fallback always carries `_raw_bytes_hex`.
    assert sample.payload["_raw_bytes_hex"] == "deadbeefcafebabe"


def test_peek_dds_samples_known_topics_unchanged_payload_shape(
    mock_adapter: MockAdapter,
) -> None:
    """The two original fixture topics must not grow `_decode_status`: clients
    pinned on the old payload shape would break.
    """
    well = mock_adapter.peek_dds_samples("/dds/well_matched", count=3)
    for sample in well.samples:
        assert "_decode_status" not in sample.payload

    mismatch = mock_adapter.peek_dds_samples("/dds/qos_mismatch", count=1)
    for sample in mismatch.samples:
        assert "_decode_status" not in sample.payload


def test_mock_participants_span_three_vendors(mock_adapter: MockAdapter) -> None:
    """The mock bus demos multi-vendor discovery: Cyclone, Fast DDS and Dust DDS."""
    vendors = {p.vendor for p in mock_adapter.list_participants()}
    assert vendors == {"cyclone", "fast", "dust"}


def test_mock_mismatch_scan_envelope(mock_adapter) -> None:
    scan = mock_adapter.detect_qos_mismatches()
    assert scan.mode_effective == "mock"
    (report,) = scan.reports
    assert report.topic == "/dds/qos_mismatch"
    assert report.incompatible_policies == ["Reliability"]
    assert (report.details[0].requested, report.details[0].offered) == ("RELIABLE", "BEST_EFFORT")
    assert report.reader_participant_name and report.writer_participant_name
    assert scan.not_matched == []
    assert any("/dds/topicforge/opaque" in h for h in scan.hints)
    assert "Partition" in scan.policies_checked and scan.policies_unchecked


def test_mock_mismatch_scan_topic_scope(mock_adapter) -> None:
    assert mock_adapter.detect_qos_mismatches("/dds/well_matched").reports == []


def test_mock_header_messages_use_the_nested_stamp_shape(mock_adapter: MockAdapter) -> None:
    sample = mock_adapter.sample_messages("/scan", 1).samples[0]
    stamp = sample.payload["header"]["stamp"]  # type: ignore[index]
    assert stamp["sec"] * 1_000_000_000 + stamp["nanosec"] == sample.timestamp_ns
    assert sample.stamp_source == "header"
    assert not any(key.startswith("col_") for key in sample.payload)


def test_mock_bag_samples_follow_the_stamp_contract() -> None:
    from topicforge.adapters.ros2_mock.fixtures import MOCK_BAG_SAMPLES

    for samples in MOCK_BAG_SAMPLES.values():
        for sample in samples:
            assert sample.stamp_source in ("header", "recorded", "payload")
            assert sample.recorded_ns is not None
            assert "_msgtype" not in sample.payload


def test_a_filtered_mock_peek_has_no_rate(mock_adapter: MockAdapter) -> None:
    result = mock_adapter.peek_bag_samples("/tmp/demo.mcap", "/rosout", 50, min_log_level="info")
    assert result.count > 0 and result.rate is None


def test_a_mock_peek_without_a_fixture_says_so(mock_adapter: MockAdapter) -> None:
    result = mock_adapter.peek_bag_samples("/tmp/demo.mcap", "/never/recorded", 5)
    assert result.count == 0 and result.samples == []
    assert result.note == (
        "Mock: no sample fixture for this topic; this says nothing about a real bag."
    )
