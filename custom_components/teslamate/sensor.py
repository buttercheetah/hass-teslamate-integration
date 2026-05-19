"""Sensor platform for TeslaMate."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import TeslaMateCoordinator
from .entities.catalog import EntityKind, TeslaMateSensorDescription
from .entity import TeslaMateEntity
from .helpers import (
    bar_to_psi,
    get_active_route_field,
    parse_numeric,
    parse_timestamp,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up TeslaMate sensors."""
    coordinator: TeslaMateCoordinator = entry.runtime_data

    @callback
    def _add_entities(entities: list[TeslaMateSensor]) -> None:
        async_add_entities(entities)

    coordinator.register_add_entities("sensor", _add_entities)


class TeslaMateSensor(TeslaMateEntity, SensorEntity):
    """TeslaMate sensor entity."""

    entity_description: TeslaMateSensorDescription

    def __init__(
        self,
        coordinator: TeslaMateCoordinator,
        car_id: str,
        description: TeslaMateSensorDescription,
    ) -> None:
        """Initialize sensor."""
        super().__init__(coordinator, car_id, description)

    @property
    def native_value(self):
        """Return sensor state."""
        desc = self.entity_description
        state = self.car_state

        if desc.kind == EntityKind.DERIVED_TPMS_PSI:
            bar = parse_numeric(state.get_value(desc.source_pressure_metric))
            return bar_to_psi(bar)

        if desc.kind == EntityKind.DERIVED_ACTIVE_ROUTE_FIELD:
            return get_active_route_field(
                state.get_value("active_route"), desc.active_route_field or ""
            )

        metric = desc.source_metric
        if not metric:
            return None

        payload = state.get_value(metric)

        if desc.kind == EntityKind.NUMERIC:
            return parse_numeric(payload)
        if desc.kind == EntityKind.TIMESTAMP:
            return parse_timestamp(payload)

        return payload
