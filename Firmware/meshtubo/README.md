# Board definition for the v1.0 board

For ZephCore commit `c35dfe1`, with its pinned Zephyr and SDK 1.0.1. One definition covers both processor modules. Pins come from `MT3/fab/net.xml`. **It has only been compiled, never run on hardware.**

| Build | Flash | RAM on LP(10), 192 KB | RAM on LP(15), 256 KB |
|---|---|---|---|
| **Repeater** | 220 KB | **66 KB (34 %)** | 66 KB (25 %) |
| Room server | 213 KB | 67 KB (34 %) | not built |
| Companion, 450 contacts | 352 KB | does not fit, 8 KB over | 205 KB (78 %) |
| Companion, 350 contacts | 352 KB | 189 KB (96 %) | not built |
| Companion, 300 contacts | 352 KB | 182 KB (92 %) | not built |

Sizes are in units of 1000 bytes. RAM includes stacks and fixed buffers. The repeater claims little else while running, but its peak use has not been measured.

## Build

Copy this folder to `zephcore/boards/nrf54l/meshtubo`, then:

```sh
west build -b meshtubo/nrf54l10/cpuapp zephcore --pristine --no-sysbuild -- -DEXTRA_CONF_FILE="boards/common/repeater.conf"
```

Use `meshtubo/nrf54l15/cpuapp` for the LP(15). For a companion on the LP(10), set `CONFIG_ZEPHCORE_MAX_CONTACTS=300`.

## Still to do

- Confirm the battery reading on a real board. The radio's oscillator voltage, power mode and interrupt pin are the ones in Ebyte's own demo.
- Turn on a watchdog. This board has none yet.
- Check whether the E73 has its own 32 MHz crystal capacitors. The setting here assumes it does, and Ebyte does not say.
- Read the two charger status pins, and restart the charger through P2.08.
- Turn on `set lowbatt on` when setting up each node. It stops repeating below 3.3 V and hibernates below 3.2 V.
- Bluetooth is off in the repeater build. Setup and updates use J3.
