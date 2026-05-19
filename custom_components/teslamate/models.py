"""Data models for TeslaMate MQTT topics."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

TOPIC_PREFIX_SEGMENT_RE = re.compile(r"^[a-zA-Z0-9_-]+$")


def normalize_topic_prefix(prefix: str) -> str:
    """Strip whitespace and slashes from a topic prefix."""
    return prefix.strip().strip("/")


def is_valid_topic_prefix(prefix: str) -> bool:
    """Return True if prefix is one or more valid MQTT path segments."""
    normalized = normalize_topic_prefix(prefix)
    if not normalized:
        return False
    return all(
        TOPIC_PREFIX_SEGMENT_RE.match(segment)
        for segment in normalized.split("/")
    )


@dataclass
class TopicMatch:
    """Parsed TeslaMate MQTT topic."""

    car_id: str
    metric: str


@dataclass
class CarState:
    """Cached MQTT values for a single vehicle."""

    car_id: str
    values: dict[str, Any] = field(default_factory=dict)
    display_name: str | None = None
    model: str | None = None

    def set_value(self, metric: str, payload: str) -> None:
        """Store a raw payload for a metric."""
        self.values[metric] = payload
        if metric == "display_name":
            self.display_name = payload
        elif metric == "model":
            self.model = payload

    def get_value(self, metric: str) -> Any:
        """Return cached value for a metric."""
        return self.values.get(metric)


def build_topic_pattern(prefix: str) -> re.Pattern[str]:
    """Build regex to match {prefix}/cars/{car_id}/{metric}."""
    escaped = re.escape(normalize_topic_prefix(prefix))
    return re.compile(rf"^{escaped}/cars/(?P<car_id>\d+)/(?P<metric>.+)$")


def parse_topic(pattern: re.Pattern[str], topic: str) -> TopicMatch | None:
    """Parse an MQTT topic into car_id and metric."""
    match = pattern.match(topic)
    if not match:
        return None
    return TopicMatch(car_id=match.group("car_id"), metric=match.group("metric"))
