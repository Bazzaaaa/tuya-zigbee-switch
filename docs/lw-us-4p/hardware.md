# Hardware: UNSH LW-US-4P

> **Safety.** The board's low-voltage side is **not isolated from mains**. Never probe, solder or connect a programmer while the board is connected to mains, and never apply mains and 3.3 V together. Disconnect the switch from the circuit and work on it at the bench.

## Identity

| | |
|---|---|
| Product | Generic AliExpress "UNSH" 4-gang touch wall switch (US-style panel) |
| Board | `LW-US-4P_V1.2_20260603` |
| Module | Tuya ZTU, SoC Telink TLSR8258 |
| Stock firmware identity | `_TZ3000_ggl9xhem` / `TS0004` |
| Supply on the module | VCC = 3.3 V |

## Module pads

Seen from the front (see the diagram [`../diagrams/telink/ZTU_front.png`](../diagrams/telink/ZTU_front.png)):

- Left edge, top to bottom: `D3 D7 C0 SWS B6 A0 A1`
- Right edge, top to bottom: `NC D4 C1 RST C4 RX/B7 TX/B1`
- Bottom edge, left to right: `C2 C3 D2 B4 B5 GND VCC`

## Pin map (found by continuity testing)

| Pin | Function | Notes |
|---|---|---|
| C2, C3, D2, B4 | Relay drivers, gangs 1 to 4 | Via the 6-pin header and a transistor array |
| D3, D7, B6, D4 | Capacitive touch IC outputs, buttons 1 to 4 | Active low with pull-up assumed; polarity unverified |
| B5 | Network LED | Controlled by `network_led` |
| C4 | Common of the four blue LED resistors | Treated as **one shared backlight** |
| A0, A1, B1, B7, C0, C1 | Not connected | |

Red LEDs are not driven by the MCU. Under the custom firmware they follow the relays; under stock they stayed on. The reason is unknown (see [status.md](status.md)).

## Config string

```
ggl9xhem;TS0004-LW4P;SD3u;RC2;SD7u;RC3;SB6u;RD2;SD4u;RB4;LB5;IC4;
```

| Token | Meaning |
|---|---|
| `ggl9xhem` | Manufacturer suffix (`_TZ3000_ggl9xhem`) |
| `TS0004-LW4P` | Zigbee model reported by the custom firmware |
| `SD3u` | Switch (touch input) on D3, pull-up |
| `RC2` | Relay on C2, paired with the preceding switch |
| `LB5` | Network LED on B5 |
| `IC4` | **Fork-specific:** one shared backlight on C4 (an `i` instead of `I` inverts it) |

Switches and relays are paired by order of appearance: D3→C2, D7→C3, B6→D2, D4→B4. There is no `M` (momentary) flag; see open question 1 in [status.md](status.md). Syntax reference: [../contribute/device_db_explained.md](../contribute/device_db_explained.md).

## Programming access

For a wire flash you need SWS, RST, 3V3 and GND (pads above). The 3-pin `J2` header is plausibly SWS/3V3/GND but **has not been verified**. The normal route is OTA, which needs no soldering; see [install.md](install.md). Wire flashing background: [../flashing/telink.md](../flashing/telink.md).

## No way back

The stock flash was **never dumped**. Once the custom firmware is on a unit there is no supported route back to the stock firmware. Test on a spare unit first.
