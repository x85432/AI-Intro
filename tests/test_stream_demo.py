"""Tests for examples/stream_demo/trend.py."""
import importlib.util
from pathlib import Path

TREND = Path(__file__).parent.parent / "examples" / "stream_demo" / "trend.py"


def new_tracker():
    spec = importlib.util.spec_from_file_location("stream_demo_trend", TREND)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.TrendTracker()


def test_two_records_with_the_same_timestamp_do_not_crash():
    tracker = new_tracker()
    results = [
        tracker.update({"ts": "2026-11-23 10:00:00", "value": 20.0}),
        tracker.update({"ts": "2026-11-23 10:00:00", "value": 24.0}),
        # average goes from 20 to 24 over one minute, so the rise is still reported
        tracker.update({"ts": "2026-11-23 10:01:00", "value": 28.0}),
    ]
    assert results == ["flat", "flat", "rising"]


def test_same_timestamp_then_falling_below_zero():
    tracker = new_tracker()
    results = [
        tracker.update({"ts": "2026-11-23 10:00:00", "value": 18.0}),
        tracker.update({"ts": "2026-11-23 10:00:00", "value": 0.0}),
        tracker.update({"ts": "2026-11-23 10:01:00", "value": -18.0}),
    ]
    assert results == ["flat", "flat", "falling"]
