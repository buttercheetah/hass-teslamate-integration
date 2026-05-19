# TeslaMate Home Assistant Integration

A custom Home Assistant integration that discovers Tesla vehicles from [TeslaMate](https://github.com/teslamate-org/teslamate) MQTT topics and creates sensors, binary sensors, and device trackers grouped per vehicle.

## How this was built (read this first)

**This integration exists only because of AI—and it was 100% vibe coded.**

There is no carefully planned architecture doc, no months of manual refactoring, and no guarantee that every edge case was thought through ahead of time. The project was built conversationally: describe what TeslaMate publishes over MQTT, paste errors from Home Assistant logs, tweak the topic prefix, fix whatever broke next, repeat.

In practice that means:

- **AI wrote almost all of the code.** Implementation, debugging, HACS setup, and README updates were done with coding assistants (e.g. Cursor). A human steered goals and tested on a real instance; the agents did the typing.
- **“Vibe coded” = iterative, not polished.** Features landed when they felt right in the moment—nested MQTT prefixes, device renaming from `display_name`, entity description fixes—not from a formal spec. Some paths are well tested; others are “works on my setup.”
- **You should expect rough edges.** If something misbehaves, open an issue with logs and your MQTT topic layout. PRs and reports are welcome; this is a community-style integration, not a vendor product.

If you need battle-tested, hand-maintained HA integrations, use official or long-established community projects. If you want TeslaMate in HA and you are fine trying something that was shipped at the speed of vibes + AI, you are in the right place.

## Prerequisites

1. **TeslaMate** with MQTT enabled ([MQTT integration docs](https://docs.teslamate.org/docs/integrations/mqtt))
2. **Home Assistant MQTT integration** configured with your broker (Settings → Devices & services → Add integration → MQTT)

This integration uses Home Assistant's MQTT connection. Broker host, username, password, and TLS are configured in the MQTT integration—not in TeslaMate.

## Installation

### HACS (recommended)

This repository is structured for [HACS](https://hacs.xyz/) custom repository installation.

**One-time setup**

1. Install [HACS](https://hacs.xyz/docs/setup/download/) if you have not already.
2. Open **HACS → Integrations** (top right menu → **Custom repositories**).
3. Add this repository:
   - **Repository:** `https://gitlab.iefi.xyz/bhghdhfh/hass-teslamate-integration`
   - **Category:** Integration
4. Click **Add**.

**Install the integration**

1. In HACS → **Integrations**, search for **TeslaMate**.
2. Click **Download**, then restart Home Assistant when prompted.

Or use this [My Home Assistant](https://my.home-assistant.io/) link (replace `owner`/`repository` if you use a fork):

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=noahliby&repository=hass-teslamate-integration&category=integration)

**After restart**, configure TeslaMate under **Settings → Devices & services → Add integration**.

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

## Publishing updates (maintainers)

HACS installs from the repository default branch (`master`) unless you publish [GitHub releases](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository). Tag releases (e.g. `v0.2.0`) so users can pick a version in HACS.

Recommended GitHub repository topics: `home-assistant`, `hacs`, `hacs-integration`, `teslamate`, `mqtt`, `tesla`.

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
