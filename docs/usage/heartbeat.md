# HA heartbeat (automatic fallback to a dumb switch)

The firmware can watch a *Home Assistant liveness signal* instead of only the
ZigBee network state. While HA (through Zigbee2MQTT) writes a heartbeat value,
the configured relay modes (including `detached`, i.e. decoupled mode) stay in
effect. If HA stops writing for **10 seconds**, every gang falls back to normal
button control (`short_press`) so the lights always work from the wall.

The heartbeat does **not** restore decoupled mode when HA returns. HA must set
the relay modes again — that keeps "dumb" the safe default.

## Requirements

- Firmware from this branch (`add-unsh-lw-us-4p`).
- The trimmed Z2M converter `zigbee2mqtt/converters/lw_us_4p_minimal.js`
  installed as an external converter. See [updating.md](../lw-us-4p/install.md)
  (`enable_external_js: true` is required).
- After installing the converter: restart Z2M, then Interview + Reconfigure
  the device so the new `heartbeat` entity appears.

## What the converter exposes

A writable number entity `number.<device>_heartbeat` on the first switch
endpoint. It maps to ZCL cluster `genOnOffSwitchCfg` (`0x0007`), attribute
`0xff06` (uint32). The value is not interpreted by the firmware — only the
time of the write matters. Unix timestamp seconds are a convenient value.

> [!NOTE]
> The 10 s timeout is **armed only after the first heartbeat received since the switch booted**. A later heartbeat does not restore decoupling after an expiry: Home Assistant must set the relay mode again (see the automations below).

## Home Assistant setup

### 1. Send the heartbeat

Replace `number.lw_us_4p_heartbeat` with the entity ID Z2M created for your
device. A 2–3 second interval gives 3–5 missed beats of tolerance before the
10 s timeout.

```yaml
alias: LW-US-4P - HA heartbeat
trigger:
  - platform: time_pattern
    seconds: /2
action:
  - service: number.set_value
    target:
      entity_id: number.lw_us_4p_heartbeat
    data:
      value: "{{ now() | as_timestamp | int }}"
mode: single
```

### 2. Re-apply decoupled mode after HA/Z2M comes back

If you use `detached` mode, set it again on HA start and when the Z2M device
becomes available. Adjust the entity IDs to match your device naming.

```yaml
alias: LW-US-4P - restore decoupled mode
trigger:
  - platform: homeassistant
    event: start
  - platform: state
    entity_id: binary_sensor.lw_us_4p_availability
    from: "off"
    to: "on"
action:
  - service: select.select_option
    target:
      entity_id:
        - select.lw_us_4p_switch_0_relay_mode
        - select.lw_us_4p_switch_1_relay_mode
        - select.lw_us_4p_switch_2_relay_mode
        - select.lw_us_4p_switch_3_relay_mode
    data:
      option: detached
mode: single
```

Enable Z2M device availability (`availability: true` in Z2M configuration, or
per device) if you want the availability trigger. Without it, the HA-start
trigger alone still covers an HA reboot.

## Behaviour summary

| Situation | Buttons control relays? |
| --- | --- |
| HA writes heartbeats, relay mode set to `detached` | No (HA/binds control them) |
| HA/Z2M down for > 10 s | Yes, all gangs |
| HA returns, heartbeat resumes, mode not re-applied | Yes, all gangs |
| HA re-applies `detached` | No, HA/binds control them again |
| Device reboot / ZigBee network lost | Yes, all gangs |

The fallback is RAM-only: it is never written to NVM, and relay mode has not
been restored from NVM since the network-loss fallback was added. So a reboot
always starts in dumb mode until HA sets the mode again.
