# TeslaMate

Connect Home Assistant to your [TeslaMate](https://github.com/teslamate-org/teslamate) vehicles over MQTT.

Built with AI assistance and vibe coding—see the repository README for details.

## After installation

1. Ensure the **MQTT** integration is connected to the same broker as TeslaMate.
2. Go to **Settings → Devices & services → Add integration → TeslaMate**.
3. Set the **topic prefix** to everything before `/cars/` in your MQTT topics.
   - Example: `teslamate/cars/1/state` → prefix `teslamate`
   - Example: `teslamate/teslamate/cars/3/healthy` → prefix `teslamate/teslamate`

Each vehicle appears as its own device with sensors, binary sensors, and device trackers. Device names use the MQTT `display_name` topic.
