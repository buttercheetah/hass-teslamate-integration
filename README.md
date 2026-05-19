# TeslaMate Home Assistant Integration

A custom Home Assistant integration that discovers Tesla vehicles from [TeslaMate](https://github.com/teslamate-org/teslamate) MQTT topics and creates sensors, binary sensors, and device trackers grouped per vehicle.

## Prerequisites

1. **TeslaMate** with MQTT enabled ([MQTT integration docs](https://docs.teslamate.org/docs/integrations/mqtt))
2. **Home Assistant MQTT integration** configured with your broker (Settings → Devices & services → Add integration → MQTT)

This integration uses Home Assistant's MQTT connection. Broker host, username, password, and TLS are configured in the MQTT integration—not in TeslaMate.

## Installation

### HACS (recommended)

1. Add this repository as a [custom repository](https://hacs.xyz/docs/faq/custom_repositories/) in HACS
2. Install **TeslaMate** from the Integrations category
3. Restart Home Assistant

### Manual

Copy `custom_components/teslamate` into your Home Assistant `config/custom_components/` directory and restart Home Assistant.

## Configuration

1. Ensure the **MQTT** integration is connected to the same broker TeslaMate uses
2. Go to **Settings → Devices & services → Add integration**
3. Search for **TeslaMate**
4. Enter your **topic prefix** (default: `teslamate`)

Topics are expected at `{prefix}/cars/{car_id}/{metric}` (e.g. `teslamate/cars/1/battery_level`). If your broker uses a nested prefix (e.g. `teslamate/teslamate/cars/3/healthy`), set the topic prefix to `teslamate/teslamate`.

## Multi-car support

Each car ID discovered under `{prefix}/cars/` becomes a separate device in Home Assistant with its own entities. Entity unique IDs follow the pattern `teslamate_{car_id}_{metric}`.

## Entities

The integration exposes the full [TeslaMate MQTT catalog](https://docs.teslamate.org/docs/integrations/mqtt), including:

- Vehicle status, battery, charging, climate, TPMS
- Per-door open sensors
- Location and active route device trackers
- Derived entities: parking brake, TPMS psi, active route fields

## Development

```bash
# Run unit tests (no Home Assistant required)
python -m pytest tests/
```

For live testing, mount `custom_components/teslamate` into a Home Assistant dev config and publish sample MQTT messages:

```bash
mosquitto_pub -h localhost -t teslamate/cars/1/display_name -m "My Tesla" -r
mosquitto_pub -h localhost -t teslamate/cars/1/model -m "3" -r
mosquitto_pub -h localhost -t teslamate/cars/1/battery_level -m "85" -r
```

## Manual test checklist

- [ ] MQTT integration shows connected
- [ ] Add TeslaMate integration with correct topic prefix
- [ ] Vehicle device appears after MQTT messages (retained messages help on restart)
- [ ] Sensors update when publishing new values
- [ ] Second car ID creates a second device without entity ID conflicts
- [ ] Active route sensors unavailable when `active_route` JSON contains `error`
- [ ] Location device tracker shows map coordinates from `location` JSON

## License

MIT
