"""Tests for TeslaMate topic parsing."""

from teslamate.helpers import (
    active_route_available,
    bar_to_psi,
    get_active_route_field,
    miles_to_km,
    parse_active_route,
    parse_boolean,
    parse_location,
    parse_numeric,
)
from teslamate.models import (
    build_topic_pattern,
    is_valid_topic_prefix,
    normalize_topic_prefix,
    parse_topic,
)

ACTIVE_ROUTE_OK = """{
  "destination": "Home",
  "energy_at_arrival": 73,
  "miles_to_arrival": 6.485299,
  "minutes_to_arrival": 23.466667,
  "traffic_minutes_delay": 0.0,
  "location": {"latitude": 35.278131, "longitude": -120.744801},
  "error": null
}"""

ACTIVE_ROUTE_ERROR = """{"error": "No active route available"}"""


class TestTopicParser:
    """Test MQTT topic parsing."""

    def test_parse_valid_topic(self):
        """Parse standard TeslaMate topic."""
        pattern = build_topic_pattern("teslamate")
        result = parse_topic(pattern, "teslamate/cars/1/battery_level")
        assert result is not None
        assert result.car_id == "1"
        assert result.metric == "battery_level"

    def test_parse_custom_prefix(self):
        """Parse topic with custom prefix."""
        pattern = build_topic_pattern("mytesla")
        result = parse_topic(pattern, "mytesla/cars/2/state")
        assert result is not None
        assert result.car_id == "2"
        assert result.metric == "state"

    def test_parse_nested_prefix(self):
        """Parse topic with multi-segment prefix."""
        pattern = build_topic_pattern("teslamate/teslamate")
        result = parse_topic(pattern, "teslamate/teslamate/cars/3/healthy")
        assert result is not None
        assert result.car_id == "3"
        assert result.metric == "healthy"

    def test_reject_invalid_topic(self):
        """Reject non-matching topics."""
        pattern = build_topic_pattern("teslamate")
        assert parse_topic(pattern, "other/cars/1/state") is None
        assert parse_topic(pattern, "teslamate/cars/abc/state") is None
        assert (
            parse_topic(pattern, "teslamate/teslamate/cars/1/state") is None
        )


class TestTopicPrefixValidation:
    """Test topic prefix normalization and validation."""

    def test_normalize_strips_slashes(self):
        """Strip leading and trailing slashes."""
        assert normalize_topic_prefix("/teslamate/teslamate/") == "teslamate/teslamate"

    def test_valid_single_and_nested_prefix(self):
        """Accept single-segment and nested prefixes."""
        assert is_valid_topic_prefix("teslamate")
        assert is_valid_topic_prefix("teslamate/teslamate")

    def test_reject_invalid_prefix(self):
        """Reject empty or invalid segments."""
        assert not is_valid_topic_prefix("")
        assert not is_valid_topic_prefix("//")
        assert not is_valid_topic_prefix("tesla mate")
        assert not is_valid_topic_prefix("teslamate//extra")


class TestHelpers:
    """Test payload parsing helpers."""

    def test_parse_location(self):
        """Parse location JSON."""
        lat, lon = parse_location('{"latitude": 35.1, "longitude": -120.2}')
        assert lat == 35.1
        assert lon == -120.2

    def test_parse_boolean(self):
        """Parse boolean strings."""
        assert parse_boolean("true") is True
        assert parse_boolean("false") is False
        assert parse_boolean("true", inverted=True) is False

    def test_parse_numeric(self):
        """Parse numeric values."""
        assert parse_numeric("88.5") == 88.5
        assert parse_numeric("") is None

    def test_bar_to_psi(self):
        """Convert bar to psi."""
        assert bar_to_psi(2.9) == round(2.9 * 14.50377, 2)

    def test_miles_to_km(self):
        """Convert miles to km."""
        assert miles_to_km(10) == round(10 * 1.60934, 2)

    def test_active_route_available(self):
        """Detect active route availability."""
        assert active_route_available(ACTIVE_ROUTE_OK) is True
        assert active_route_available(ACTIVE_ROUTE_ERROR) is False

    def test_parse_active_route(self):
        """Parse active route JSON."""
        data = parse_active_route(ACTIVE_ROUTE_OK)
        assert data is not None
        assert data["destination"] == "Home"
        assert parse_active_route(ACTIVE_ROUTE_ERROR) is None

    def test_get_active_route_field(self):
        """Extract active route fields."""
        assert (
            get_active_route_field(ACTIVE_ROUTE_OK, "destination") == "Home"
        )
        distance = get_active_route_field(ACTIVE_ROUTE_OK, "miles_to_arrival")
        assert distance == miles_to_km(6.485299)
