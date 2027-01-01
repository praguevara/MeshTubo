# Firmware

The board runs MeshCore through [ZephCore](https://github.com/liquidraver/ZephCore), commit `c35dfe1`, with its pinned Zephyr and SDK 1.0.1. [`meshtubo/`](meshtubo/) is the board definition that it needs. **It has been compiled, but never run on a real board.**

## Build it

Copy `meshtubo/` to `zephcore/boards/nrf54l/meshtubo` in the ZephCore source, then:

```sh
west build -b meshtubo/nrf54l10/cpuapp zephcore --pristine --no-sysbuild -- -DEXTRA_CONF_FILE="boards/common/repeater.conf"
```

For the larger LP(15) module use `meshtubo/nrf54l15/cpuapp`. For a companion on the LP(10), set `CONFIG_ZEPHCORE_MAX_CONTACTS=300`.

| Build | Storage | Memory on LP(10), 192 KB | Memory on LP(15), 256 KB |
|---|---|---|---|
| **Repeater** | 220 KB | **66 KB (34 %)** | 66 KB (25 %) |
| Room server | 213 KB | 67 KB (34 %) | not built |
| Companion, 300 contacts | 352 KB | 182 KB (92 %) | not built |
| Companion, 450 contacts | 352 KB | does not fit | 205 KB (78 %) |

## Load it

**Connect the antenna first: the radio transmits 10 seconds after every start.**

1. Power the board from its cell.
2. With a Raspberry Pi Debug Probe, connect its D port to J3 with three wires: SC to CLK, SD to DIO, and GND to GND. It has no wire for 3V3. Then:

   ```sh
   pip install pyocd
   pyocd load -t nrf54l build/zephyr/zephyr.hex
   ```

   This also unlocks a new chip by erasing it. `west flash --recover` works only with a J-Link, which also needs J3's 3V3 on its VTref pin.
3. Go on with [the settings](../docs/settings.md).

## What it does not do yet

- **Restart the charger.** The charger stops after 6 hours, or 1.5 hours from a flat cell, until the next morning. Raising P2.08 for a moment restarts it. Firmware should do this only when the cell is not hot, cold or full, and limit the repeats, so that a bad cell is not charged forever. It must also lower the pin again if it crashes.
- **Watchdog.** None is turned on.
- **Charger status.** The two status pins are wired but not read.
- **Bluetooth in the repeater.** It is off, so setup and updates use J3.

## Joining two regions with different spreading factors

**The board can do it, but the firmware for it still has to be written.** For example, one node could join a region on SF8 to one on SF10.

- **Today it works one way.** With [`set extra.sf`](../docs/settings.md#useful-commands) the node hears both regions at once, but repeats everything on its main spreading factor. So SF8 hears SF10, and SF10 hears nothing back.
- **What to write:** note which spreading factor each packet came in on, send it again on the other one, then go back to listening to both. Each packet must cross only once, or the two regions echo each other.
- **Same frequency and bandwidth:** the main spreading factor is the lower one, and the others can be up to four steps above it. The radio then hears both regions all the time, except while it transmits.
- **Different frequency or bandwidth:** the radio has to take turns, so it misses some packets.
- **Airtime:** both regions share the 10 % transmit limit. One step up in spreading factor takes about twice as long to send, so repeat only what the other region needs.

To confirm on the first board: the battery reading, and the processor's crystal setting. The setting assumes that the E73 module has its own crystal capacitors, which Ebyte does not say.
