"""Binary sensor platform for TeslaMate."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import TeslaMateCoordinator
from .entities.catalog import EntityKind, TeslaMateBinarySensorDescription
from .entity import TeslaMateEntity
from .helpers import parse_boolean


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up TeslaMate binary sensors."""
    coordinator: TeslaMateCoordinator = entry.runtime_data

    @callback
    def _add_entities(entities: list[TeslaMateBinarySensor]) -> None:
        async_add_entities(entities)

    coordinator.register_add_entities("binary_sensor", _add_entities)


class TeslaMateBinarySensor(TeslaMateEntity, BinarySensorEntity):
    """TeslaMate binary sensor entity."""

    entity_description: TeslaMateBinarySensorDescription

    def __init__(
        self,
        coordinator: TeslaMateCoordinator,
        car_id: str,
        description: TeslaMateBinarySensorDescription,
    ) -> None:
        """Initialize binary sensor."""
        super().__init__(coordinator, car_id, description)

    @property
    def is_on(self) -> bool | None:
        """Return binary sensor state."""
        desc = self.entity_description
        state = self.car_state

        if desc.kind == EntityKind.DERIVED_PARK_BRAKE:
            shift = state.get_value("shift_state")
            if shift is None:
                return None
            return shift == "P"

        metric = desc.source_metric
        if not metric:
            return None

        payload = state.get_value(metric)

        if desc.kind == EntityKind.BOOLEAN_INVERTED:
            return parse_boolean(payload, inverted=True)
        if desc.kind == EntityKind.BOOLEAN:
            return parse_boolean(payload)

        return None
