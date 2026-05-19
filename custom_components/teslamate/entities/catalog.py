"""Declarative entity catalog for TeslaMate MQTT topics."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Literal

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntityDescription,
)
from homeassistant.components.device_tracker import TrackerEntityDescription
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfLength,
    UnitOfPower,
    UnitOfPressure,
    UnitOfSpeed,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.helpers.entity import EntityCategory

PlatformType = Literal["sensor", "binary_sensor", "device_tracker"]


class EntityKind(Enum):
    """How entity state is derived."""

    STRING = "string"
    NUMERIC = "numeric"
    BOOLEAN = "boolean"
    BOOLEAN_INVERTED = "boolean_inverted"
    TIMESTAMP = "timestamp"
    JSON_LOCATION = "json_location"
    JSON_ACTIVE_ROUTE = "json_active_route"
    DERIVED_PARK_BRAKE = "derived_park_brake"
    DERIVED_TPMS_PSI = "derived_tpms_psi"
    DERIVED_ACTIVE_ROUTE_FIELD = "derived_active_route_field"


@dataclass(frozen=True, kw_only=True)
class TeslaMateSensorDescription(SensorEntityDescription):
    """Description of a TeslaMate sensor entity."""

    kind: EntityKind = EntityKind.STRING
    source_metric: str | None = None
    source_pressure_metric: str | None = None
    active_route_field: str | None = None
    requires_active_route: bool = False


@dataclass(frozen=True, kw_only=True)
class TeslaMateBinarySensorDescription(BinarySensorEntityDescription):
    """Description of a TeslaMate binary sensor entity."""

    kind: EntityKind = EntityKind.BOOLEAN
    source_metric: str | None = None
    requires_active_route: bool = False


@dataclass(frozen=True, kw_only=True)
class TeslaMateDeviceTrackerDescription(TrackerEntityDescription):
    """Description of a TeslaMate device tracker entity."""

    kind: EntityKind = EntityKind.JSON_LOCATION
    source_metric: str | None = None
    requires_active_route: bool = False


def _sensors() -> list[TeslaMateSensorDescription]:
    """Return sensor entity descriptions."""
    return [
        TeslaMateSensorDescription(
            key="display_name",
            name="Display Name",
            source_metric="display_name",
            icon="mdi:car",
        ),
        TeslaMateSensorDescription(
            key="state",
            name="State",
            source_metric="state",
            icon="mdi:car-connected",
        ),
        TeslaMateSensorDescription(
            key="since",
            name="Since",
            source_metric="since",
            kind=EntityKind.TIMESTAMP,
            device_class=SensorDeviceClass.TIMESTAMP,
            icon="mdi:clock-outline",
        ),
        TeslaMateSensorDescription(
            key="version",
            name="Version",
            source_metric="version",
            icon="mdi:alphabetical",
        ),
        TeslaMateSensorDescription(
            key="update_version",
            name="Update Version",
            source_metric="update_version",
            icon="mdi:alphabetical",
        ),
        TeslaMateSensorDescription(
            key="model",
            name="Model",
            source_metric="model",
        ),
        TeslaMateSensorDescription(
            key="trim_badging",
            name="Trim Badging",
            source_metric="trim_badging",
            icon="mdi:shield-star-outline",
        ),
        TeslaMateSensorDescription(
            key="exterior_color",
            name="Exterior Color",
            source_metric="exterior_color",
            icon="mdi:palette",
        ),
        TeslaMateSensorDescription(
            key="wheel_type",
            name="Wheel Type",
            source_metric="wheel_type",
        ),
        TeslaMateSensorDescription(
            key="spoiler_type",
            name="Spoiler Type",
            source_metric="spoiler_type",
            icon="mdi:car-sports",
        ),
        TeslaMateSensorDescription(
            key="center_display_state",
            name="Center Display State",
            source_metric="center_display_state",
        ),
        TeslaMateSensorDescription(
            key="geofence",
            name="Geofence",
            source_metric="geofence",
            icon="mdi:earth",
        ),
        TeslaMateSensorDescription(
            key="shift_state",
            name="Shift State",
            source_metric="shift_state",
            icon="mdi:car-shift-pattern",
        ),
        TeslaMateSensorDescription(
            key="power",
            name="Power",
            source_metric="power",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.POWER,
            native_unit_of_measurement=UnitOfPower.WATT,
            icon="mdi:flash",
        ),
        TeslaMateSensorDescription(
            key="speed",
            name="Speed",
            source_metric="speed",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.SPEED,
            native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR,
            icon="mdi:speedometer",
        ),
        TeslaMateSensorDescription(
            key="heading",
            name="Heading",
            source_metric="heading",
            kind=EntityKind.NUMERIC,
            native_unit_of_measurement="°",
            icon="mdi:compass",
        ),
        TeslaMateSensorDescription(
            key="elevation",
            name="Elevation",
            source_metric="elevation",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.DISTANCE,
            native_unit_of_measurement=UnitOfLength.METERS,
            icon="mdi:image-filter-hdr",
        ),
        TeslaMateSensorDescription(
            key="inside_temp",
            name="Inside Temp",
            source_metric="inside_temp",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.TEMPERATURE,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            icon="mdi:thermometer-lines",
        ),
        TeslaMateSensorDescription(
            key="outside_temp",
            name="Outside Temp",
            source_metric="outside_temp",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.TEMPERATURE,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            icon="mdi:thermometer-lines",
        ),
        TeslaMateSensorDescription(
            key="odometer",
            name="Odometer",
            source_metric="odometer",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.DISTANCE,
            native_unit_of_measurement=UnitOfLength.KILOMETERS,
            icon="mdi:counter",
        ),
        TeslaMateSensorDescription(
            key="est_battery_range",
            name="Est Battery Range",
            source_metric="est_battery_range_km",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.DISTANCE,
            native_unit_of_measurement=UnitOfLength.KILOMETERS,
            icon="mdi:gauge",
        ),
        TeslaMateSensorDescription(
            key="rated_battery_range",
            name="Rated Battery Range",
            source_metric="rated_battery_range_km",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.DISTANCE,
            native_unit_of_measurement=UnitOfLength.KILOMETERS,
            icon="mdi:gauge",
        ),
        TeslaMateSensorDescription(
            key="ideal_battery_range",
            name="Ideal Battery Range",
            source_metric="ideal_battery_range_km",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.DISTANCE,
            native_unit_of_measurement=UnitOfLength.KILOMETERS,
            icon="mdi:gauge",
        ),
        TeslaMateSensorDescription(
            key="battery_level",
            name="Battery Level",
            source_metric="battery_level",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.BATTERY,
            native_unit_of_measurement=PERCENTAGE,
            icon="mdi:battery-80",
        ),
        TeslaMateSensorDescription(
            key="usable_battery_level",
            name="Usable Battery Level",
            source_metric="usable_battery_level",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.BATTERY,
            native_unit_of_measurement=PERCENTAGE,
            icon="mdi:battery-80",
        ),
        TeslaMateSensorDescription(
            key="charge_energy_added",
            name="Charge Energy Added",
            source_metric="charge_energy_added",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.ENERGY,
            state_class=SensorStateClass.TOTAL,
            native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            icon="mdi:battery-charging",
        ),
        TeslaMateSensorDescription(
            key="charge_limit_soc",
            name="Charge Limit Soc",
            source_metric="charge_limit_soc",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.BATTERY,
            native_unit_of_measurement=PERCENTAGE,
            icon="mdi:battery-charging-100",
        ),
        TeslaMateSensorDescription(
            key="charging_state",
            name="Charging State",
            source_metric="charging_state",
            icon="mdi:battery-charging",
        ),
        TeslaMateSensorDescription(
            key="charger_actual_current",
            name="Charger Actual Current",
            source_metric="charger_actual_current",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.CURRENT,
            native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
            icon="mdi:lightning-bolt",
        ),
        TeslaMateSensorDescription(
            key="charger_phases",
            name="Charger Phases",
            source_metric="charger_phases",
            icon="mdi:sine-wave",
        ),
        TeslaMateSensorDescription(
            key="charger_power",
            name="Charger Power",
            source_metric="charger_power",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.POWER,
            native_unit_of_measurement=UnitOfPower.KILO_WATT,
            icon="mdi:lightning-bolt",
        ),
        TeslaMateSensorDescription(
            key="charger_voltage",
            name="Charger Voltage",
            source_metric="charger_voltage",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.VOLTAGE,
            native_unit_of_measurement=UnitOfElectricPotential.VOLT,
            icon="mdi:lightning-bolt",
        ),
        TeslaMateSensorDescription(
            key="charge_current_request",
            name="Charge Current Request",
            source_metric="charge_current_request",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.CURRENT,
            native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
            icon="mdi:lightning-bolt",
        ),
        TeslaMateSensorDescription(
            key="charge_current_request_max",
            name="Charge Current Request Max",
            source_metric="charge_current_request_max",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.CURRENT,
            native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
            icon="mdi:lightning-bolt",
        ),
        TeslaMateSensorDescription(
            key="scheduled_charging_start_time",
            name="Scheduled Charging Start Time",
            source_metric="scheduled_charging_start_time",
            kind=EntityKind.TIMESTAMP,
            device_class=SensorDeviceClass.TIMESTAMP,
            icon="mdi:clock-outline",
        ),
        TeslaMateSensorDescription(
            key="time_to_full_charge",
            name="Time To Full Charge",
            source_metric="time_to_full_charge",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.DURATION,
            native_unit_of_measurement=UnitOfTime.HOURS,
            icon="mdi:clock-outline",
        ),
        TeslaMateSensorDescription(
            key="tpms_pressure_fl",
            name="TPMS Pressure Front Left",
            source_metric="tpms_pressure_fl",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.PRESSURE,
            native_unit_of_measurement=UnitOfPressure.BAR,
            icon="mdi:car-tire-alert",
        ),
        TeslaMateSensorDescription(
            key="tpms_pressure_fr",
            name="TPMS Pressure Front Right",
            source_metric="tpms_pressure_fr",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.PRESSURE,
            native_unit_of_measurement=UnitOfPressure.BAR,
            icon="mdi:car-tire-alert",
        ),
        TeslaMateSensorDescription(
            key="tpms_pressure_rl",
            name="TPMS Pressure Rear Left",
            source_metric="tpms_pressure_rl",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.PRESSURE,
            native_unit_of_measurement=UnitOfPressure.BAR,
            icon="mdi:car-tire-alert",
        ),
        TeslaMateSensorDescription(
            key="tpms_pressure_rr",
            name="TPMS Pressure Rear Right",
            source_metric="tpms_pressure_rr",
            kind=EntityKind.NUMERIC,
            device_class=SensorDeviceClass.PRESSURE,
            native_unit_of_measurement=UnitOfPressure.BAR,
            icon="mdi:car-tire-alert",
        ),
        # Derived TPMS psi sensors
        TeslaMateSensorDescription(
            key="tpms_pressure_fl_psi",
            name="TPMS Pressure Front Left (psi)",
            kind=EntityKind.DERIVED_TPMS_PSI,
            source_pressure_metric="tpms_pressure_fl",
            device_class=SensorDeviceClass.PRESSURE,
            native_unit_of_measurement=UnitOfPressure.PSI,
            suggested_display_precision=2,
            icon="mdi:car-tire-alert",
        ),
        TeslaMateSensorDescription(
            key="tpms_pressure_fr_psi",
            name="TPMS Pressure Front Right (psi)",
            kind=EntityKind.DERIVED_TPMS_PSI,
            source_pressure_metric="tpms_pressure_fr",
            device_class=SensorDeviceClass.PRESSURE,
            native_unit_of_measurement=UnitOfPressure.PSI,
            suggested_display_precision=2,
            icon="mdi:car-tire-alert",
        ),
        TeslaMateSensorDescription(
            key="tpms_pressure_rl_psi",
            name="TPMS Pressure Rear Left (psi)",
            kind=EntityKind.DERIVED_TPMS_PSI,
            source_pressure_metric="tpms_pressure_rl",
            device_class=SensorDeviceClass.PRESSURE,
            native_unit_of_measurement=UnitOfPressure.PSI,
            suggested_display_precision=2,
            icon="mdi:car-tire-alert",
        ),
        TeslaMateSensorDescription(
            key="tpms_pressure_rr_psi",
            name="TPMS Pressure Rear Right (psi)",
            kind=EntityKind.DERIVED_TPMS_PSI,
            source_pressure_metric="tpms_pressure_rr",
            device_class=SensorDeviceClass.PRESSURE,
            native_unit_of_measurement=UnitOfPressure.PSI,
            suggested_display_precision=2,
            icon="mdi:car-tire-alert",
        ),
        # Active route derived sensors
        TeslaMateSensorDescription(
            key="active_route_destination",
            name="Active Route Destination",
            kind=EntityKind.DERIVED_ACTIVE_ROUTE_FIELD,
            active_route_field="destination",
            requires_active_route=True,
            icon="mdi:map-marker",
        ),
        TeslaMateSensorDescription(
            key="active_route_energy_at_arrival",
            name="Active Route Energy At Arrival",
            kind=EntityKind.DERIVED_ACTIVE_ROUTE_FIELD,
            active_route_field="energy_at_arrival",
            requires_active_route=True,
            device_class=SensorDeviceClass.BATTERY,
            native_unit_of_measurement=PERCENTAGE,
            icon="mdi:battery-80",
        ),
        TeslaMateSensorDescription(
            key="active_route_distance_to_arrival",
            name="Active Route Distance To Arrival",
            kind=EntityKind.DERIVED_ACTIVE_ROUTE_FIELD,
            active_route_field="miles_to_arrival",
            requires_active_route=True,
            device_class=SensorDeviceClass.DISTANCE,
            native_unit_of_measurement=UnitOfLength.KILOMETERS,
            icon="mdi:map-marker-distance",
        ),
        TeslaMateSensorDescription(
            key="active_route_minutes_to_arrival",
            name="Active Route Minutes To Arrival",
            kind=EntityKind.DERIVED_ACTIVE_ROUTE_FIELD,
            active_route_field="minutes_to_arrival",
            requires_active_route=True,
            device_class=SensorDeviceClass.DURATION,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            icon="mdi:clock-outline",
        ),
        TeslaMateSensorDescription(
            key="active_route_traffic_minutes_delay",
            name="Active Route Traffic Minutes Delay",
            kind=EntityKind.DERIVED_ACTIVE_ROUTE_FIELD,
            active_route_field="traffic_minutes_delay",
            requires_active_route=True,
            device_class=SensorDeviceClass.DURATION,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            icon="mdi:clock-alert-outline",
        ),
    ]


def _binary_sensors() -> list[TeslaMateBinarySensorDescription]:
    """Return binary sensor entity descriptions."""
    return [
        TeslaMateBinarySensorDescription(
            key="healthy",
            name="Healthy",
            source_metric="healthy",
            kind=EntityKind.BOOLEAN,
            icon="mdi:heart-pulse",
        ),
        TeslaMateBinarySensorDescription(
            key="update_available",
            name="Update Available",
            source_metric="update_available",
            kind=EntityKind.BOOLEAN,
            icon="mdi:alarm",
        ),
        TeslaMateBinarySensorDescription(
            key="locked",
            name="Locked",
            source_metric="locked",
            kind=EntityKind.BOOLEAN_INVERTED,
            device_class=BinarySensorDeviceClass.LOCK,
        ),
        TeslaMateBinarySensorDescription(
            key="sentry_mode",
            name="Sentry Mode",
            source_metric="sentry_mode",
            kind=EntityKind.BOOLEAN,
            icon="mdi:cctv",
        ),
        TeslaMateBinarySensorDescription(
            key="windows_open",
            name="Windows Open",
            source_metric="windows_open",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.WINDOW,
            icon="mdi:car-door",
        ),
        TeslaMateBinarySensorDescription(
            key="doors_open",
            name="Doors Open",
            source_metric="doors_open",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.DOOR,
            icon="mdi:car-door",
        ),
        TeslaMateBinarySensorDescription(
            key="driver_front_door_open",
            name="Driver Front Door Open",
            source_metric="driver_front_door_open",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.DOOR,
            icon="mdi:car-door",
        ),
        TeslaMateBinarySensorDescription(
            key="driver_rear_door_open",
            name="Driver Rear Door Open",
            source_metric="driver_rear_door_open",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.DOOR,
            icon="mdi:car-door",
        ),
        TeslaMateBinarySensorDescription(
            key="passenger_front_door_open",
            name="Passenger Front Door Open",
            source_metric="passenger_front_door_open",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.DOOR,
            icon="mdi:car-door",
        ),
        TeslaMateBinarySensorDescription(
            key="passenger_rear_door_open",
            name="Passenger Rear Door Open",
            source_metric="passenger_rear_door_open",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.DOOR,
            icon="mdi:car-door",
        ),
        TeslaMateBinarySensorDescription(
            key="trunk_open",
            name="Trunk Open",
            source_metric="trunk_open",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.OPENING,
            icon="mdi:car-side",
        ),
        TeslaMateBinarySensorDescription(
            key="frunk_open",
            name="Frunk Open",
            source_metric="frunk_open",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.OPENING,
            icon="mdi:car-side",
        ),
        TeslaMateBinarySensorDescription(
            key="is_user_present",
            name="Is User Present",
            source_metric="is_user_present",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.PRESENCE,
            icon="mdi:human-greeting",
        ),
        TeslaMateBinarySensorDescription(
            key="is_climate_on",
            name="Is Climate On",
            source_metric="is_climate_on",
            kind=EntityKind.BOOLEAN,
            icon="mdi:fan",
        ),
        TeslaMateBinarySensorDescription(
            key="is_preconditioning",
            name="Is Preconditioning",
            source_metric="is_preconditioning",
            kind=EntityKind.BOOLEAN,
            icon="mdi:fan",
        ),
        TeslaMateBinarySensorDescription(
            key="plugged_in",
            name="Plugged In",
            source_metric="plugged_in",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.PLUG,
            icon="mdi:ev-station",
        ),
        TeslaMateBinarySensorDescription(
            key="charge_port_door_open",
            name="Charge Port Door Open",
            source_metric="charge_port_door_open",
            kind=EntityKind.BOOLEAN,
            device_class=BinarySensorDeviceClass.OPENING,
            icon="mdi:ev-plug-tesla",
        ),
        TeslaMateBinarySensorDescription(
            key="tpms_soft_warning_fl",
            name="TPMS Soft Warning Front Left",
            source_metric="tpms_soft_warning_fl",
            kind=EntityKind.BOOLEAN,
            icon="mdi:car-tire-alert",
        ),
        TeslaMateBinarySensorDescription(
            key="tpms_soft_warning_fr",
            name="TPMS Soft Warning Front Right",
            source_metric="tpms_soft_warning_fr",
            kind=EntityKind.BOOLEAN,
            icon="mdi:car-tire-alert",
        ),
        TeslaMateBinarySensorDescription(
            key="tpms_soft_warning_rl",
            name="TPMS Soft Warning Rear Left",
            source_metric="tpms_soft_warning_rl",
            kind=EntityKind.BOOLEAN,
            icon="mdi:car-tire-alert",
        ),
        TeslaMateBinarySensorDescription(
            key="tpms_soft_warning_rr",
            name="TPMS Soft Warning Rear Right",
            source_metric="tpms_soft_warning_rr",
            kind=EntityKind.BOOLEAN,
            icon="mdi:car-tire-alert",
        ),
        TeslaMateBinarySensorDescription(
            key="park_brake",
            name="Parking Brake",
            kind=EntityKind.DERIVED_PARK_BRAKE,
            icon="mdi:car-brake-parking",
        ),
    ]


def _device_trackers() -> list[TeslaMateDeviceTrackerDescription]:
    """Return device tracker entity descriptions."""
    return [
        TeslaMateDeviceTrackerDescription(
            key="location",
            name="Location",
            source_metric="location",
            kind=EntityKind.JSON_LOCATION,
            icon="mdi:crosshairs-gps",
        ),
        TeslaMateDeviceTrackerDescription(
            key="active_route_location",
            name="Active Route Location",
            kind=EntityKind.JSON_ACTIVE_ROUTE,
            requires_active_route=True,
            icon="mdi:crosshairs-gps",
        ),
    ]


SENSOR_DESCRIPTIONS: list[TeslaMateSensorDescription] = _sensors()
BINARY_SENSOR_DESCRIPTIONS: list[TeslaMateBinarySensorDescription] = _binary_sensors()
DEVICE_TRACKER_DESCRIPTIONS: list[TeslaMateDeviceTrackerDescription] = _device_trackers()


def descriptions_for_platform(
    platform: PlatformType,
) -> (
    list[TeslaMateSensorDescription]
    | list[TeslaMateBinarySensorDescription]
    | list[TeslaMateDeviceTrackerDescription]
):
    """Return entity descriptions for a platform."""
    if platform == "sensor":
        return SENSOR_DESCRIPTIONS
    if platform == "binary_sensor":
        return BINARY_SENSOR_DESCRIPTIONS
    return DEVICE_TRACKER_DESCRIPTIONS
