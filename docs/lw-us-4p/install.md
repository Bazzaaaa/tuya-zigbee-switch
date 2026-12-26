# Installing the custom firmware (OTA via Zigbee2MQTT)

This is the supported route for the UNSH LW-US-4P: no soldering, done from Zigbee2MQTT (Z2M). Written for Z2M running as the Home Assistant OS add-on.

> **Read first**
> - **Test on a spare unit.** The stock firmware was never dumped, so there is no supported way back to stock.
> - Work on the bench or with the circuit isolated. Never open a unit that is connected to mains.
> - The stock OTA identifiers used here (image type 54179, manufacturer 4417) were assumed from the repo family and **not confirmed on this device**. See the checklist in [status.md](status.md).
> - The firmware images live on the branch `add-unsh-lw-us-4p`, **not on `main`**. All URLs below use that branch.

## Step 1: Load the converters in Z2M

You need two external converters, both in the Z2M `external_converters/` folder (on HAOS: the add-on's config directory, next to `configuration.yaml`):

| File | Use |
|---|---|
| `tuya_with_ota.js` | Lets Z2M offer OTA for the **stock** device (Z2M's built-in definition does not show the OTA tab) |
| `lw_us_4p_minimal.js` | Defines the **custom firmware** device (`TS0004-LW4P`) with the trimmed entity set |

Both are in [`zigbee2mqtt/converters/`](../../zigbee2mqtt/converters). Do **not** also load `switch_custom.js`; it is the generated full-entity converter for the same model and would conflict with `lw_us_4p_minimal.js`.

Enable external converters in `configuration.yaml`:

```yaml
advanced:
  enable_external_js: true   # name may differ by Z2M version; check the Z2M docs
```

Restart Z2M. The stock switch should now show an **OTA** tab.

## Step 2: Point Z2M at this fork's OTA index

In Z2M go to **Settings → OTA updates → OTA index override file name** and set:

```
https://raw.githubusercontent.com/Bazzaaaa/tuya-zigbee-switch/refs/heads/add-unsh-lw-us-4p/zigbee2mqtt/ota/index_router.json
```

Use `index_router.json` (the device is a router). **Do not use the `-FORCE` index** for the stock-to-custom conversion. The `index_end_device*.json` files are empty for this fork.

## Step 3: Update

1. Open the switch in Z2M, go to the **OTA** tab, check for updates, and start the update. It offers the `from_tuya` image, which the stock firmware accepts; the device then boots into the custom firmware.
2. Wait. It can take many minutes and the switch may be unresponsive while it flashes. Do not cut power.
3. When it comes back it may appear as a new definition. If entities look wrong, remove and re-pair the device, or use **Reconfigure** and re-interview it in Z2M.
4. The device should now report Zigbee model `TS0004-LW4P` and show the entities listed in [home-assistant.md](home-assistant.md).

After the first custom firmware is installed, later updates use the same index; the custom image has its own image type (47119) so it never matches stock devices.

## Step 4: Smoke test

Run through the checklist in [status.md](status.md). At minimum: each touch toggles the right relay once, and a power cycle with Zigbee down leaves the switch working as a normal toggle.

## Wire flashing (fallback only)

If OTA fails, a wire flash is possible using SWS, RST, 3V3 and GND; see [hardware.md](hardware.md) and the generic guide [../flashing/telink.md](../flashing/telink.md). The firmware binary is `bin/router/SWITCH_UNSH_LW_US_4P/tlc_switch-*.bin`. Pad locations are verified; the `J2` header is not.

## Updating later

Rebuild with the manual GitHub Actions workflow (see [development.md](development.md)); it commits new images and refreshes the OTA index automatically. Z2M picks the new version up through the same index URL.
