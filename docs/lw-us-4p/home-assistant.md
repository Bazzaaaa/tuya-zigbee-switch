# Home Assistant behaviour

How the switch appears in Home Assistant (through Zigbee2MQTT) and what it does when things go down. Converter: [`lw_us_4p_minimal.js`](../../zigbee2mqtt/converters/lw_us_4p_minimal.js).

## Entities

| Entity (Z2M name) | What it is |
|---|---|
| `relay_0` … `relay_3` | Relay on/off state and control, one per gang |
| `switch_0_press_action` … `switch_3_press_action` | What the touch button just did (press, release, long press…). Diagnostic |
| `switch_0_relay_mode` … `switch_3_relay_mode` | Decoupling dropdown: `detached`, `press_start`, `short_press`, `long_press` |
| `heartbeat` | Number on gang 1; Home Assistant writes the current Unix time here every few seconds |
| `network_led` | Controls the network LED (B5) |
| `backlight` | **One** shared on/off for all four blue LEDs (C4). Persisted across reboots. Blinks briefly on every press |
| `device_config`, per-relay `power_on_behavior` | Only while `SETUP_MODE = true` in the converter |

Press action names depend on the Z2M and converter version; check the entity in your own install.

## Relay modes

| Mode | Button does |
|---|---|
| `short_press` (default) | Toggles its own relay on a short press: normal wall-switch behaviour |
| `press_start` | Toggles its own relay immediately on touch |
| `long_press` | Toggles its own relay only on a long press |
| `detached` | Does **not** touch the relay; only reports the press so Home Assistant can decide |

## Fail-safe: what happens when things go down

The relay mode is deliberately **not restored from flash**. The firmware resets it to the default (`short_press`, ordinary toggle) when:

| Situation | Result |
|---|---|
| The switch boots | Default mode |
| The network is not joined (including while joining) | Default mode |
| The heartbeat stops for 10 s | Default mode |

So a power cut, a dead Zigbee coordinator, or a stopped Home Assistant never leaves a wall switch with dead buttons.

### Heartbeat details

- Write any value to the heartbeat attribute (`0xff06`). Each write refreshes the timer.
- The 10 s timeout is **armed only after the first heartbeat since the switch booted.** A fresh boot with no heartbeat never "expires".
- When the heartbeat is missed, decoupling is dropped. A later heartbeat does **not** bring it back: Home Assistant has to set the dropdown again.
- Full guide and example automations (heartbeat every 2 s, re-apply decoupling on start-up and when the device becomes available): [../usage/heartbeat.md](../usage/heartbeat.md).

### Known gap

If only the **switch** reboots while Home Assistant keeps running, the switch comes back in default mode. Decoupling is re-applied only by an automation that fires on the device becoming available again (see the heartbeat guide). Without that automation it stays in default mode until you set it.

## Endpoints

Switch endpoints 1 to 4 (`genOnOffSwitchCfg` + multistate input), relay endpoints 5 to 8 (`genOnOff`). Background: [../usage/endpoints.md](../usage/endpoints.md).

## Not available

No firmware double-click or multi-press. If you need it, build it in Home Assistant from the press events.
