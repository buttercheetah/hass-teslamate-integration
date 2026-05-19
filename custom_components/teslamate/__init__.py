"""The TeslaMate integration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import CONF_TOPIC_PREFIX, DOMAIN  # noqa: F401
from .coordinator import TeslaMateCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.DEVICE_TRACKER,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up TeslaMate from a config entry."""
    coordinator = TeslaMateCoordinator(
        hass, entry, entry.data[CONF_TOPIC_PREFIX]
    )
    entry.runtime_data = coordinator

    # Register platforms FIRST so add_entities callbacks are in place before
    # any retained MQTT messages start arriving.
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    await coordinator.async_start()

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload integration when options change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    coordinator: TeslaMateCoordinator = entry.runtime_data
    await coordinator.async_stop()

    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
