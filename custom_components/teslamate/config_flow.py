"""Config flow for TeslaMate."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv

from .const import CONF_TOPIC_PREFIX, DEFAULT_TOPIC_PREFIX, DOMAIN
from .models import is_valid_topic_prefix, normalize_topic_prefix


class TeslaMateConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for TeslaMate."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if not await self._mqtt_configured():
            errors["base"] = "mqtt_not_configured"

        if user_input is not None and not errors:
            prefix = normalize_topic_prefix(user_input[CONF_TOPIC_PREFIX])
            if not is_valid_topic_prefix(prefix):
                errors[CONF_TOPIC_PREFIX] = "invalid_topic_prefix"
            else:
                await self.async_set_unique_id(prefix)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="TeslaMate",
                    data={CONF_TOPIC_PREFIX: prefix},
                )

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_TOPIC_PREFIX, default=DEFAULT_TOPIC_PREFIX
                ): cv.string,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> TeslaMateOptionsFlow:
        """Get the options flow."""
        return TeslaMateOptionsFlow()

    async def _mqtt_configured(self) -> bool:
        """Return True if MQTT integration is configured."""
        return mqtt_config_entry_enabled(self.hass)


class TeslaMateOptionsFlow(config_entries.OptionsFlow):
    """Handle TeslaMate options."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Manage options."""
        errors: dict[str, str] = {}

        if user_input is not None:
            prefix = normalize_topic_prefix(user_input[CONF_TOPIC_PREFIX])
            if not is_valid_topic_prefix(prefix):
                errors[CONF_TOPIC_PREFIX] = "invalid_topic_prefix"
            else:
                self.hass.config_entries.async_update_entry(
                    self.config_entry,
                    data={**self.config_entry.data, CONF_TOPIC_PREFIX: prefix},
                    unique_id=prefix,
                )
                await self.hass.config_entries.async_reload(
                    self.config_entry.entry_id
                )
                return self.async_create_entry(title="", data={})

        current = self.config_entry.data.get(
            CONF_TOPIC_PREFIX, DEFAULT_TOPIC_PREFIX
        )

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_TOPIC_PREFIX, default=current): cv.string,
                }
            ),
            errors=errors,
        )


def mqtt_config_entry_enabled(hass: HomeAssistant) -> bool:
    """Return True if MQTT is configured."""
    return bool(hass.config_entries.async_entries("mqtt"))
