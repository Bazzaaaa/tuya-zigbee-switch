# Development

## Repository map

| Path | What it is |
|---|---|
| `device_db.yaml` | Device definition. The only entry is `SWITCH_UNSH_LW_US_4P` |
| `src/` | Firmware source (C). Mostly upstream; fork changes listed below |
| `tests/` | Python tests against a host-side simulator ("stub") |
| `bin/router/SWITCH_UNSH_LW_US_4P/` | **Generated** firmware images (committed by CI) |
| `zigbee2mqtt/ota/` | **Generated** OTA indexes |
| `zigbee2mqtt/converters/` | `lw_us_4p_minimal.js` is hand-maintained; `switch_custom.js` and `tuya_with_ota.js` are **generated** |
| `zha/`, `homed/`, `zigbee2mqtt/converters_v1/` | Generated for other stacks; not used by the owner |
| `docs/supported_devices.md` | **Generated**: do not edit by hand |
| `docs/lw-us-4p/` | Docs for this fork |
| `docs/contribute/`, `docs/flashing/`, `docs/updating.md`, `docs/faq.md`, … | Inherited from upstream; see [upstream_readme.md](../upstream_readme.md) |
| `.github/workflows/` | `build-lw-us-4p.yml` (manual build), `test.yml` (lint + tests) |

## Build

Normal route: GitHub → **Actions** → **build-lw-us-4p** → **Run workflow**, on the branch you want. It builds the Telink firmware, regenerates converters, commits the new `bin/` and `zigbee2mqtt/` outputs, and freezes OTA links to the commit it just made.

Local equivalent (needs the Telink toolchain, which the workflow installs):

```sh
make telink/tools/all
make setup_venv
BOARD=SWITCH_UNSH_LW_US_4P DEVICE_TYPE=router make board/build
make tools/update_converters
```

`make tools/unused_image_type` suggests a free image type for a new device.

## Tests

```sh
make stub/build stub/build_end_device
python3 -m pytest tests
```

`test.yml` also runs an uncrustify format check on C code. Run it before pushing C changes.

## Changes compared with upstream

1. **`I<pin>` config entry redefined**: one shared backlight (genBasic `0xff03`, boolean, stored in NV item 35, inverts for 50 ms on each press). Upstream uses `I` for per-switch indicator LEDs, so **device entries written for upstream will not work unchanged**.
2. **`relay_mode` is not restored from NV.** It is reset to the default on boot, whenever the network is not joined, and on heartbeat expiry. The NV layout is unchanged; writes are still stored but ignored on load.
3. **Heartbeat** (genOnOffSwitchCfg `0xff06`, 10 s timeout, armed after the first heartbeat since boot).
4. **Trimmed repo and workflows** to the single device and Telink only.
5. **Curated converter** `lw_us_4p_minimal.js`.

Relevant code: `src/zigbee/switch_cluster.c`, `src/zigbee/basic_cluster.c`, `src/base_components/led.c`, `src/device_config/config_parser.c`. Tests: `tests/test_relay_mode_defaults.py`, `tests/test_heartbeat.py`, `tests/test_backlight.py`.

## Rules of thumb

- Don't edit generated files by hand; change the source and rebuild.
- Never push to or open pull requests against upstream by accident: this fork's `origin` is `Bazzaaaa/tuya-zigbee-switch`.
- Keep private data (full IEEE addresses, network keys, emails) out of this public repo.
- Merging upstream: expect conflicts around `device_db.yaml`, `config_parser.c`, `switch_cluster.c` and the converters.
