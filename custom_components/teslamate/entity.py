"""Base entity for TeslaMate."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity, EntityDescription

from .const import DOMAIN, MODEL_MAP
from .coordinator import TeslaMateCoordinator
from .models import CarState


class TeslaMateEntity(Entity):
    """Base TeslaMate entity."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(
        self,
        coordinator: TeslaMateCoordinator,
        car_id: str,
        description: EntityDescription,
    ) -> None:
        """Initialize the entity."""
        self.coordinator = coordinator
        self.car_id = car_id
        self.entity_description = description
        assert description.key is not None
        self._attr_unique_id = f"teslamate_{car_id}_{description.key}"

    @property
    def car_state(self) -> CarState:
        """Return cached car state."""
        return self.coordinator.get_car(self.car_id)

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info for this car."""
        state = self.car_state
        model_code = state.model
        model_name = MODEL_MAP.get(model_code, f"Model {model_code}") if model_code else None
        return DeviceInfo(
            identifiers={(DOMAIN, f"car_{self.car_id}")},
            manufacturer="Tesla",
            model=model_name,
            name=state.display_name or f"Tesla {self.car_id}",
        )

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        if not getattr(self.entity_description, "requires_active_route", False):
            return True
        return self.coordinator.active_route_available(self.car_id)

    async def async_added_to_hass(self) -> None:
        """Register update listener."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self.coordinator.async_add_listener(self._handle_coordinator_update)
        )

    def _handle_coordinator_update(self) -> None:
        """Handle updated data."""
        self.async_write_ha_state()
