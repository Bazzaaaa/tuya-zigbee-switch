# Project status: UNSH LW-US-4P custom firmware

_Last updated: 2026-12-26. Update this file whenever something is verified, decided or changed. It is the single source of truth for "where are we"._

## What this repo is for

This repository is a **single-device fork** of [romasku/tuya-zigbee-switch](https://github.com/romasku/tuya-zigbee-switch). It exists to build and ship **custom open-source Zigbee firmware for one product**: a generic AliExpress "UNSH" 4-gang touch wall switch.

| | |
|---|---|
| Board marking | `LW-US-4P_V1.2_20260603` |
| Module | Tuya ZTU (Telink TLSR8258) |
| Stock Zigbee identity | `_TZ3000_ggl9xhem` / `TS0004` |
| Custom firmware identity | Zigbee model `TS0004-LW4P` |
| Zigbee stack | Zigbee2MQTT (Home Assistant OS add-on) |

Everything not needed for that device (other boards, Silicon Labs targets, factory dumps) was removed. The upstream firmware code is otherwise intact, so upstream improvements can still be merged in.

## Goal

Replace the stock firmware over the air with firmware that gives, per gang:

1. **Decoupled ("detached") mode**: the touch button no longer switches its relay directly; Home Assistant decides what a press does.
2. **A clean, small Home Assistant entity set**: relay state, press action, and a decoupling dropdown per gang. No bloat.
3. **Safe fallback**: when Zigbee or Home Assistant is down, the switch must behave like a normal press-to-toggle wall switch, so the lights never stop working.
4. Control of the on-board **network LED** and **backlight**.
5. Behaviour comparable to the owner's existing ESPHome switches (press type, button state, relay state, backlight).

## Done

- [x] Device added to `device_db.yaml` as `SWITCH_UNSH_LW_US_4P` (the only entry); repo trimmed to this one device.
- [x] Pinout found by continuity testing and encoded in the config string (see [hardware.md](hardware.md)).
- [x] Firmware builds in CI (Telink only, manual workflow `build-lw-us-4p.yml`). Images and OTA indexes are committed on the work branch.
- [x] OTA path defined: a `from_tuya` image (accepted by the stock firmware) and the real custom image, served through a fork-specific OTA index.
- [x] Curated Zigbee2MQTT converter `lw_us_4p_minimal.js` with a trimmed entity set.
- [x] **Safe default relay mode**: decoupling is *not* restored from flash. On boot, whenever the network is not joined, and when the Home Assistant heartbeat stops, the relay mode falls back to the default (button toggles its own relay). Covered by unit tests.
- [x] **Home Assistant heartbeat** (attribute `0xff06`, 10 s timeout) so Home Assistant loss is detected. See [../usage/heartbeat.md](../usage/heartbeat.md).
- [x] **Shared backlight** on pin C4 (attribute `0xff03`, persisted, blinks on press) and **network LED** on B5 (attribute `0xff01`).
- [x] Host-side test suite passes (239 tests at the time of writing; `make stub/build stub/build_end_device`, then `python3 -m pytest tests`).
- [x] Documentation rewritten (this set).

## In progress

- [ ] Hardware verification of the whole feature set (checklist below). The firmware has been built and the tests pass, but **nothing in the checklist is recorded here as confirmed on a real unit yet**. The maintainer should tick items as they are verified.

## To do / not done

- [ ] Verify the checklist below on real hardware and mark items.
- [ ] Decide the **switch mode** question (see open questions): `M` flag or not.
- [ ] Set `SETUP_MODE = false` in `lw_us_4p_minimal.js` once the config is final, so the extra setup entities disappear.
- [ ] Merge `add-unsh-lw-us-4p` into `main` (or make it the default branch). At the time of writing `main` only holds upstream code plus the Telink-only workflow; **all the device work lives on `add-unsh-lw-us-4p`**.
- [ ] Optional: dump the stock flash from a spare unit so a way back to stock exists.
- [ ] Optional: offer the device entry upstream as a pull request.
- [ ] Optional: firmware-side double/multi-press (upstream has this as work in progress; here, double-click would have to be done in Home Assistant).
- [ ] Possible gap: if only the *switch* reboots while Home Assistant stays up, decoupling is not re-applied until the next heartbeat-triggered automation or reconfigure. See [home-assistant.md](home-assistant.md).
- [ ] Remaining upstream-era docs still describe other devices (`faq.md`, `known_issues.md`, `changelog_fw.md`, `flashing/silabs.md`, `flashing/zbminil2.md`). They carry a banner but have not been rewritten.

## Hardware verification checklist

Tick when confirmed on a real unit. Do not tick on the strength of the unit tests.

- [ ] OTA from stock to custom succeeds, and the device reappears in Z2M as `TS0004-LW4P`.
- [ ] Stock OTA identifiers (image type 54179, manufacturer 4417) are right: the stock firmware accepts the `from_tuya` image. _(These were assumed from the repo family, never read from the device.)_
- [ ] Gang order: button 1 operates relay 1, and so on, matching the physical layout.
- [ ] A single touch toggles the relay **once** (not twice). Relevant to the `M` question below.
- [ ] Press action reports correctly (press, release, long press).
- [ ] Each decoupling mode works: detached, press_start, short_press, long_press.
- [ ] After a power cycle, with Zigbee unavailable, a touch toggles its own relay.
- [ ] Heartbeat: stopping it for more than 10 s returns the switch to normal toggle; restoring decoupling after Home Assistant returns.
- [ ] Backlight polarity: `backlight = on` lights the blue LEDs (otherwise swap `I` for `i` in the config string).
- [ ] Network LED (B5) blinks while not joined and follows the attribute once joined.
- [ ] `neutral: required` and `device_type: router` are correct for this unit (assumptions).

## Open questions

1. **Switch mode / the `M` flag.** The config string has no `M`, so the default switch mode is *toggle*: the relay toggles on both press **and** release. If the touch IC outputs a short pulse, a single touch may toggle twice. If so, add `M` (momentary) to each switch entry and rebuild. Unverified.
2. **Gang order.** Pairing is by order of appearance (D3→C2, D7→C3, B6→D2, D4→B4). The physical order was not confirmed.
3. **Red LEDs.** They follow the relays under custom firmware but stayed always on under stock. No MCU pin is left for them, so they are not firmware controlled. Cause unknown.
4. **Backlight polarity.** The `i` in `IC4` inverts the pin; whether that is correct is unverified. The four blue LEDs share one pin and cannot be controlled individually.
5. **`J2` header.** A 3-pin header that is plausibly SWS/3V3/GND. Unverified.
6. **Stock firmware was never dumped.** There is no supported way back to stock.
7. **Neutral and device type.** `neutral: required` and `router` are assumptions.

## Decisions log

| Decision | Why |
|---|---|
| Fork trimmed to one device | The owner only needs this board; removes unrelated bins, Silicon Labs tooling and CI that failed (403 downloading a Silicon Labs tool). |
| Telink-only manual build workflow | The upstream all-device workflow could not run in CI for this fork. |
| Relay mode not restored from flash | A switch that boots decoupled with no Home Assistant would have dead buttons. Home Assistant re-applies decoupling when it is available. |
| Heartbeat armed only after the first heartbeat since boot | A fresh boot must not trip a timeout for a feature nothing has enabled. |
| `I<pin>` config entry redefined as one shared backlight | The four blue LEDs share a single pin. This is **incompatible with upstream's** `I` meaning (per-switch indicator). |
| Curated converter instead of the generated `switch_custom.js` | Keeps the Home Assistant UI small. Load one or the other, never both. |
| Image type 47119 for the custom image | Chosen with `make tools/unused_image_type`. |
