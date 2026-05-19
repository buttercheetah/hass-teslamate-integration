"""Device tracker platform for TeslaMate."""

from __future__ import annotations

from homeassistant.components.device_tracker import TrackerEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import TeslaMateCoordinator
from .entities.catalog import EntityKind, TeslaMateDeviceTrackerDescription
from .entity import TeslaMateEntity
from .helpers import parse_location


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up TeslaMate device trackers."""
    coordinator: TeslaMateCoordinator = entry.runtime_data

    @callback
    def _add_entities(entities: list[TeslaMateDeviceTracker]) -> None:
        async_add_entities(entities)

    coordinator.register_add_entities("device_tracker", _add_entities)


class TeslaMateDeviceTracker(TeslaMateEntity, TrackerEntity):
    """TeslaMate device tracker entity."""

    entity_description: TeslaMateDeviceTrackerDescription

    def __init__(
        self,
        coordinator: TeslaMateCoordinator,
        car_id: str,
        description: TeslaMateDeviceTrackerDescription,
    ) -> None:
        """Initialize device tracker."""
        super().__init__(coordinator, car_id, description)
        self._attr_source_type = "gps"

    @property
    def latitude(self) -> float | None:
        """Return latitude."""
        if self.entity_description.kind == EntityKind.JSON_LOCATION:
            payload = self.car_state.get_value("location")
            lat, _ = parse_location(payload) if payload else (None, None)
            return lat

        route = self.coordinator.get_active_route(self.car_id)
        if route and route.get("location"):
            loc = route["location"]
            try:
                return float(loc.get("latitude"))
            except (TypeError, ValueError):
                return None
        return None

    @property
    def longitude(self) -> float | None:
        """Return longitude."""
        if self.entity_description.kind == EntityKind.JSON_LOCATION:
            payload = self.car_state.get_value("location")
            _, lon = parse_location(payload) if payload else (None, None)
            return lon

        route = self.coordinator.get_active_route(self.car_id)
        if route and route.get("location"):
            loc = route["location"]
            try:
                return float(loc.get("longitude"))
            except (TypeError, ValueError):
                return None
        return None
