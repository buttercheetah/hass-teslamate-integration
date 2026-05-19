"""Helper functions for parsing TeslaMate MQTT payloads."""

from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import Any

from .const import BAR_TO_PSI, MILES_TO_KM

_LOGGER = logging.getLogger(__name__)


def parse_json_payload(payload: str) -> dict[str, Any] | None:
    """Parse a JSON MQTT payload."""
    try:
        data = json.loads(payload)
    except (json.JSONDecodeError, TypeError):
        _LOGGER.debug("Failed to parse JSON payload: %s", payload)
        return None
    if not isinstance(data, dict):
        return None
    return data


def parse_active_route(payload: str) -> dict[str, Any] | None:
    """Parse active_route JSON; return None if route unavailable."""
    data = parse_json_payload(payload)
    if not data or data.get("error"):
        return None
    return data


def active_route_available(payload: str | None) -> bool:
    """Return True if active route data is available."""
    if not payload:
        return False
    data = parse_json_payload(payload)
    return bool(data and not data.get("error"))


def parse_location(payload: str) -> tuple[float | None, float | None]:
    """Parse location JSON into latitude and longitude."""
    data = parse_json_payload(payload)
    if not data:
        return None, None
    lat = data.get("latitude")
    lon = data.get("longitude")
    try:
        return float(lat), float(lon)
    except (TypeError, ValueError):
        return None, None


def parse_boolean(payload: str | None, *, inverted: bool = False) -> bool | None:
    """Parse TeslaMate true/false string."""
    if payload is None:
        return None
    value = payload.strip().lower() == "true"
    if inverted:
        return not value
    return value


def parse_numeric(payload: str | None) -> float | None:
    """Parse numeric MQTT payload."""
    if payload is None or payload == "":
        return None
    try:
        return float(payload)
    except (TypeError, ValueError):
        return None


def parse_timestamp(payload: str | None) -> datetime | None:
    """Parse ISO timestamp payload."""
    if not payload:
        return None
    try:
        return datetime.fromisoformat(payload.replace("Z", "+00:00"))
    except ValueError:
        return None


def bar_to_psi(bar: float | None) -> float | None:
    """Convert bar to psi."""
    if bar is None:
        return None
    return round(bar * BAR_TO_PSI, 2)


def miles_to_km(miles: float | None) -> float | None:
    """Convert miles to kilometers."""
    if miles is None:
        return None
    return round(miles * MILES_TO_KM, 2)


def get_active_route_field(
    payload: str | None, field: str
) -> str | float | None:
    """Extract a field from active_route JSON."""
    if not payload:
        return None
    data = parse_active_route(payload)
    if not data:
        return None
    value = data.get(field)
    if field == "miles_to_arrival" and value is not None:
        return miles_to_km(float(value))
    if field in ("minutes_to_arrival", "traffic_minutes_delay", "energy_at_arrival"):
        try:
            return float(value) if value is not None else None
        except (TypeError, ValueError):
            return None
    return value
