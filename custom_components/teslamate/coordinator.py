"""Coordinator for TeslaMate MQTT integration."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from homeassistant.components import mqtt
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN, MODEL_MAP
from .helpers import active_route_available, parse_active_route
from .models import (
    CarState,
    TopicMatch,
    build_topic_pattern,
    normalize_topic_prefix,
    parse_topic,
)

_LOGGER = logging.getLogger(__name__)


class TeslaMateCoordinator:
    """Manage TeslaMate MQTT subscriptions and car discovery."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        topic_prefix: str,
    ) -> None:
        """Initialize coordinator."""
        self.hass = hass
        self.entry = entry
        self.topic_prefix = normalize_topic_prefix(topic_prefix)
        self._topic_pattern = build_topic_pattern(self.topic_prefix)
        self._cars: dict[str, CarState] = {}
        self._entities: dict[str, list[Any]] = {}
        self._listeners: list[Callable[[], None]] = []
        self._unsub_mqtt: Callable[[], None] | None = None
        self._add_entities_callbacks: dict[str, list[Callable[[list], None]]] = {
            "sensor": [],
            "binary_sensor": [],
            "device_tracker": [],
        }
        self._discovered_cars: set[str] = set()
        self._entities_dispatched: set[tuple[str, str]] = set()

    @property
    def cars(self) -> dict[str, CarState]:
        """Return all known cars."""
        return self._cars

    def get_car(self, car_id: str) -> CarState:
        """Return car state, creating if needed."""
        if car_id not in self._cars:
            self._cars[car_id] = CarState(car_id=car_id)
        return self._cars[car_id]

    def register_add_entities(
        self, platform: str, callback: Callable[[list], None]
    ) -> None:
        """Register platform add_entities callback."""
        self._add_entities_callbacks[platform].append(callback)
        # Add entities for already-discovered cars
        for car_id in self._discovered_cars:
            self._dispatch_entities(car_id, platform)

    def async_add_listener(self, update_callback: Callable[[], None]) -> Callable[[], None]:
        """Listen for coordinator updates."""
        self._listeners.append(update_callback)

        def remove_listener() -> None:
            self._listeners.remove(update_callback)

        return remove_listener

    @callback
    def _notify_listeners(self) -> None:
        """Notify all listeners."""
        for listener in self._listeners:
            listener()

    async def async_start(self) -> None:
        """Subscribe to MQTT topics."""
        topic = f"{self.topic_prefix}/cars/#"
        self._unsub_mqtt = await mqtt.async_subscribe(
            self.hass,
            topic,
            self._mqtt_message_received,
            qos=0,
        )
        if self._unsub_mqtt is None:
            _LOGGER.error(
                "Failed to subscribe to %s — is the MQTT integration connected?",
                topic,
            )
            return
        _LOGGER.info(
            "Subscribed to %s (expect topics like %s/cars/1/battery_level)",
            topic,
            self.topic_prefix,
        )

    async def async_stop(self) -> None:
        """Unsubscribe from MQTT."""
        if self._unsub_mqtt:
            self._unsub_mqtt()
            self._unsub_mqtt = None
        self._add_entities_callbacks = {
            "sensor": [],
            "binary_sensor": [],
            "device_tracker": [],
        }
        self._entities_dispatched.clear()
        self._listeners.clear()

    @callback
    def _mqtt_message_received(self, msg: mqtt.ReceiveMessage) -> None:
        """Handle incoming MQTT message."""
        parsed = parse_topic(self._topic_pattern, msg.topic)
        if not parsed:
            _LOGGER.debug(
                "Ignored MQTT topic %s (configured prefix: %s)",
                msg.topic,
                self.topic_prefix,
            )
            return
        payload = msg.payload
        if isinstance(payload, bytes):
            payload = payload.decode("utf-8")
        self._handle_message(parsed, payload)

    @callback
    def _handle_message(self, parsed: TopicMatch, payload: str) -> None:
        """Process parsed MQTT message."""
        car_id = parsed.car_id
        metric = parsed.metric
        car = self.get_car(car_id)
        car.set_value(metric, payload)

        is_new_car = car_id not in self._discovered_cars
        if is_new_car:
            self._discovered_cars.add(car_id)
            _LOGGER.info(
                "Discovered TeslaMate car %s (first metric: %s)", car_id, metric
            )
            self._dispatch_entities(car_id)

        if metric in ("display_name", "model"):
            self._update_device_metadata(car_id)

        self._notify_listeners()

    @callback
    def _update_device_metadata(self, car_id: str) -> None:
        """Sync display_name / model from MQTT to the device registry."""
        car = self.get_car(car_id)
        registry = dr.async_get(self.hass)
        device = registry.async_get_device(
            identifiers={(DOMAIN, f"car_{car_id}")}
        )
        if device is None:
            return

        updates: dict[str, Any] = {}
        new_name = car.display_name or f"Tesla {car_id}"
        if device.name != new_name:
            updates["name"] = new_name
        if car.model:
            new_model = MODEL_MAP.get(car.model, f"Model {car.model}")
            if device.model != new_model:
                updates["model"] = new_model
        if updates:
            _LOGGER.debug(
                "Updating device for car %s: %s", car_id, updates
            )
            registry.async_update_device(device.id, **updates)

    def _dispatch_entities(self, car_id: str, platform: str | None = None) -> None:
        """Create entities for a discovered car."""
        from .binary_sensor import TeslaMateBinarySensor
        from .device_tracker import TeslaMateDeviceTracker
        from .entities.catalog import descriptions_for_platform
        from .sensor import TeslaMateSensor

        platform_map = {
            "sensor": (TeslaMateSensor, descriptions_for_platform("sensor")),
            "binary_sensor": (
                TeslaMateBinarySensor,
                descriptions_for_platform("binary_sensor"),
            ),
            "device_tracker": (
                TeslaMateDeviceTracker,
                descriptions_for_platform("device_tracker"),
            ),
        }

        platforms = [platform] if platform else list(platform_map.keys())

        for plat in platforms:
            dispatch_key = (car_id, plat)
            if dispatch_key in self._entities_dispatched:
                continue
            if not self._add_entities_callbacks[plat]:
                continue

            self._entities_dispatched.add(dispatch_key)
            entity_class, descriptions = platform_map[plat]
            entities = [
                entity_class(self, car_id, desc) for desc in descriptions
            ]
            if car_id not in self._entities:
                self._entities[car_id] = []
            self._entities[car_id].extend(entities)

            _LOGGER.info(
                "Adding %d %s entit%s for car %s",
                len(entities),
                plat,
                "y" if len(entities) == 1 else "ies",
                car_id,
            )
            for add_entities in self._add_entities_callbacks[plat]:
                add_entities(entities)

    def active_route_available(self, car_id: str) -> bool:
        """Return whether active route is available for a car."""
        payload = self.get_car(car_id).get_value("active_route")
        return active_route_available(payload)

    def get_active_route(self, car_id: str) -> dict[str, Any] | None:
        """Return parsed active route data."""
        payload = self.get_car(car_id).get_value("active_route")
        if not payload:
            return None
        return parse_active_route(payload)
