# Custom Zigbee firmware for the UNSH LW-US-4P 4-gang touch switch

This repository is a **single-device fork** of [romasku/tuya-zigbee-switch](https://github.com/romasku/tuya-zigbee-switch). It builds open-source Zigbee firmware for one product: a generic AliExpress "UNSH" 4-gang touch wall switch (board `LW-US-4P_V1.2_20260603`, Tuya ZTU module with a Telink TLSR8258, stock identity `_TZ3000_ggl9xhem` / `TS0004`).

It is **not** a general-purpose fork. All other devices, Silicon Labs targets and factory dumps were removed. If you want the full multi-device project, use upstream.

> **Where the work is:** all device work lives on the branch **`add-unsh-lw-us-4p`**. The `main` branch only holds upstream code plus the build workflow.

## Goal

Replace the stock firmware over the air with firmware that has, per gang:

- a **decoupled (detached) mode**, so a button press can be handled by Home Assistant instead of directly switching its relay;
- a **small Home Assistant entity set** (relay state, press action, decoupling dropdown);
- a **safe fallback**: with no Zigbee or no Home Assistant, the buttons act as a normal toggle switch.

Plus control of the network LED and the shared blue backlight. The stack is Zigbee2MQTT.

## Status at a glance

| Area | State |
|---|---|
| Device definition and pinout | Done (continuity-tested; some items unverified) |
| Firmware build and OTA images | Done (CI, manual workflow) |
| Fail-safe relay mode and HA heartbeat | Done, unit-tested (239 tests passing) |
| Network LED and shared backlight | Done in firmware |
| Z2M converter (trimmed entities) | Done; `SETUP_MODE` still on |
| **Verification on real hardware** | **Not recorded yet.** See the checklist |
| Merge to `main`, upstream PR, stock dump | To do / optional |

Details, the hardware checklist, open questions and the decisions log: **[docs/lw-us-4p/status.md](docs/lw-us-4p/status.md)**.

## Warnings

- **No way back.** The stock firmware was never dumped. Try a spare unit first.
- The board's low-voltage side is **not isolated from mains**. Only work on it unplugged and isolated.
- Several assumptions are unconfirmed on hardware (gang order, touch polarity, stock OTA IDs, router/neutral settings). Read the status page before relying on it.

## Quick start (OTA from stock, Zigbee2MQTT)

1. Load `tuya_with_ota.js` and `lw_us_4p_minimal.js` from `zigbee2mqtt/converters/` as external converters.
2. In Z2M, set the OTA index override to
   `https://raw.githubusercontent.com/Bazzaaaa/tuya-zigbee-switch/refs/heads/add-unsh-lw-us-4p/zigbee2mqtt/ota/index_router.json`
   (not the `-FORCE` file).
3. Update the switch from its OTA tab.

Full steps and caveats: **[docs/lw-us-4p/install.md](docs/lw-us-4p/install.md)**.

## Documentation

| Document | Read it for |
|---|---|
| [docs/lw-us-4p/status.md](docs/lw-us-4p/status.md) | What's done, in progress and to do; verification checklist; open questions |
| [docs/lw-us-4p/hardware.md](docs/lw-us-4p/hardware.md) | Board, pinout, config string, programming pads |
| [docs/lw-us-4p/install.md](docs/lw-us-4p/install.md) | Flashing via Zigbee2MQTT OTA |
| [docs/lw-us-4p/home-assistant.md](docs/lw-us-4p/home-assistant.md) | Entities, relay modes, fail-safe behaviour |
| [docs/usage/heartbeat.md](docs/usage/heartbeat.md) | Heartbeat setup and example automations |
| [docs/lw-us-4p/development.md](docs/lw-us-4p/development.md) | Repo map, building, tests, differences from upstream |
| [docs/upstream_readme.md](docs/upstream_readme.md) | The original upstream readme |

Other files under `docs/` (`faq.md`, `known_issues.md`, `changelog_fw.md`, `updating.md`, `contribute/`, `flashing/`) are inherited from upstream and mostly describe other devices.

## Credits and licence

Firmware base and tooling by [romasku](https://github.com/romasku/tuya-zigbee-switch) and contributors; this fork adds the LW-US-4P device and the behaviour above. See [LICENSE](LICENSE).
