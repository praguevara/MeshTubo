# MeshTubo v1.0 board

A fresh start for the board: LR2021 radio, nRF54L10 processor, and a charger set by resistors. 20 × 100 mm, two layers, parts on one side. **All checks pass, but no board has been built yet.** Test one complete node before soldering the rest.

![Schematic](schematic.png)

Open `MT3.kicad_pro` in KiCad, or read [`Schematic.pdf`](Schematic.pdf). Parts are in [`BOM.csv`](BOM.csv), costs in [`cost.csv`](cost.csv).

## Choices

| Block | Choice | Why |
|---|---|---|
| Charger | BQ25185. R1 sets 4.05 V, R2 sets 200 mA. R8 holds it on | Charging works without firmware. Firmware can restart the charger through P2.08 |
| Cold limit | R3 beside the thermistor | Charging stops near −1.3 °C and restarts near 3.8 °C |
| Protection | XB5353A, one chip with visible legs | Cuts off at 4.30 V, 2.4 V, 3 A or a short |
| Radio | Same pins as MT1-E and MT2-A | The radio firmware carries over |
| Programming | J3: SWD and UART | The processor has no USB. Use a debug probe, or a 3.3 V serial adapter once firmware is on it. **Power the board from the cell while programming**, and use J3 3V3 only as the probe's voltage reference |
| Sensors | J4: I2C, Qwiic order | Optional |

The charger is the only part with hidden pads apart from the radio and processor modules. Use the stencil and hot plate for it.

To change the voltage limit, change R1: 9.1 k is 4.05 V, 100 k is 4.10 V, 18 k is 4.20 V.

## Wiring the cell

1. Use one 21700 cell with welded tabs. Never solder to the cell itself.
2. Solder a red wire to the + tab and a black wire to the − tab. Insulate both tabs.
3. The wires end in a 2-pin JST PH plug (PHR-2), which goes into J2. Bought leads come in both polarities, so **measure before plugging in**. There is no reverse protection.
4. The cell sits in the printed [`holder-21700`](../Mechanical/tube/README.md). That holder has no metal contacts.
5. Tape TH1 to the middle of the cell. Insulate its leads well: if they touch, the charger can switch the node off until the sun returns.
6. The protector may stay off when a cell is first connected. Connect the panel once to wake it.

The panel plug is a larger JST XH, so the two cannot be swapped.

## Checks

- KiCad electrical rules: no errors or warnings.
- Every radio and processor pin matches the MT1-E netlist, except P1.14 and P2.01 (now charger status) and P1.02 and P1.03 (now the sensor bus).
- Charger and protector pins match their datasheets.
- The radio's 33 pads match Ebyte's own library file to 0.002 mm, and its pin names match the manual.
- Two separate reviews, of the circuit and of the footprints and order files, found no fault that stops the order. J2's holes were widened to 0.85 mm so the plug always goes in.
- The processor's 36 edge pads and all 40 pin names match Ebyte's drawing, which covers the LP(15), LP(10) and LP(05). The four centre ground pads are oversized and about 0.2 mm off centre, which is harmless.
- LCSC part codes and prices were looked up on 2026-12-31.

## Buying ten

About €45 a node, plus filament and solder paste. See [`cost.csv`](cost.csv) for what is live and what is estimated.

- **Let JLCPCB fit the small parts** (Economic assembly, ENIG, panel not needed). Buying them apart costs about the same, because parcels up to €150 now pay €3 duty and a €2 fee for each category of part.
- **Solder the two radio modules yourself.** JLCPCB has neither in stock, and the E80 needs its dearer Standard service.
- **Processor module:** E73-2G4M54LP(15) is sold out. The E73-2G4M54LP(10) has the same size, and Ebyte lists the same signal on every pin this board uses. It has 192 KB of memory instead of 256 KB, and 1012 KB of storage instead of 1524 KB. **The repeater firmware fits easily: 34 % of the memory and 21 % of the storage.** See [`Firmware/meshtubo`](../Firmware/meshtubo/README.md). Do not buy the LX versions: they are a different size.
- **Buying R5 yourself:** C26112 may be sold out at LCSC. C114532 has the same value and size.

Checked on 31 December 2026.

## Ordering from JLCPCB

The upload files are in [`jlcpcb/`](jlcpcb/). Rebuild them with `python3 jlcpcb.py` after any board change.

1. Upload `MeshTubo-v1.0-gerbers.zip`. Choose 2 layers, 1.6 mm, 10 pieces, **ENIG**, and turn on "Confirm production file".
2. Turn on PCB Assembly: **Economic**, top side, 10 pieces, and turn on "Confirm parts placement". No separate stencil is needed.
3. **Ask their support before paying:** "20 x 100 mm board, Economic assembly, no rails, connectors flush with the edge. Accepted?" Their terms ask for 2.5 mm between parts and the edge, but their Economic page says no rails are needed. J1, J2, J4 and a few small parts are closer than that.
4. Upload the `bom` and `placements` files. All 18 part types should match. A1, A2, J3 and TH1 are left out on purpose.
5. In the placement preview, turn the board so J1 and J2 are at the top. U1's dot must be lower right, beside the dot on the board. U2 has its three-leg side on the left, U3 on the right. The line on D1 is at K. J1 and J2 open toward the top edge, J4 toward the left edge.

KiCad's own placement file has U1, U2, U3, J1 and J2 turned the wrong way for JLCPCB. `jlcpcb.py` corrects them.

The module pads have no paste, so they arrive flat.

## Finishing and testing

Do all of this on one board before touching the others.

1. **Before the modules:** measure SYS, BAT and 3V3 to GND. None may be shorted. Solder TH1, connect the cell, then the panel once to wake the protector. Expect 3.3 V on 3V3, about 200 mA into the cell in full sun and 4.05 V at the end.
2. **Modules:** put low-temperature paste (138 °C) on their pads, including the hidden ground pads, and place both. J1, J2 and TH1 have pins under the board, so **let that end hang about 20 mm off the hot plate** or the board will not lie flat. Heat only enough to melt that paste.
3. **Inspect:** check the edge pads with a magnifier, and measure 3V3 to GND again.
4. **J3** last, with an iron, or press a probe on its holes.
5. **Program** over SWDIO and SWCLK. Fit the 868 MHz antenna before the first transmission.
6. **Measure:** average current (the winter study assumes 11 mA), the dip on 3V3 when transmitting, and whether it reaches another node.
7. **Prove:** empty the cell until it cuts off, then recover it from the panel. Chill TH1 to see charging stop. Leave the node outside for a week.

## Simulated

None of this has been measured yet.

- **Power:** 4 mV lost from cell to regulator, 7 mV to the radio, and a 16 mV dip when transmitting. In a 50 °C pipe the charger slows from 200 to 182 mA.
- **Signals:** no ringing or crosstalk problem at 8 MHz. The clock radiates at least 27 dB under the EN 55032 class B limit. Bus traffic during reception can add noise, so firmware should not poll the radio constantly.
- **Bluetooth:** the area without copper is enough. About 25 dB to spare at 10 m.
- **868 MHz:** leave pads 12 and 15 of the radio open, and never transmit without the antenna. See [the antenna](../Mechanical/tube/README.md#antenna).

- **Winter:** with the 1.5 W panel facing south in open sky, no outage in ten winters at eight of nine Spanish sites. Mountains need a grey pipe, and shade in the north needs a bigger panel. See [`Solar/v1`](../Solar/v1/README.md).

Not simulated: noise inside the modules, transmitter harmonics, static discharge.

## Still open

- **Charger timer.** The charger stops after 6 hours, or 1.5 hours from a flat cell. Firmware must raise P2.08 for a moment to restart it, only when the cell is not hot, cold or full, and keep a limit on repeats so a bad cell is not charged forever. A watchdog must reset the processor if it hangs with P2.08 high. Not written yet. See [`Solar/v1`](../Solar/v1/README.md).
- **Panel size.** The bracket holds 165 × 65 mm, which is a 1.5 W panel. Common 2 W panels are about 136 × 110 mm and do not fit.

- Firmware for the new charger. The old firmware expects the BQ25186.
- Turn on the firmware's low-battery mode with `set lowbatt on`. It stops repeating below 3.3 V and switches the radio off below 3.2 V. In simulation, transmitting below about 3.1 V trips the charger's cutoff and resets the processor.
- A logged-in JLCPCB quote, and a current panel price.
- Run the firmware on a real LP(10) board. It has only been compiled.
- XB5353A must be tested for recovery from a flat cell, and for radio transmit peaks, on the first board.
