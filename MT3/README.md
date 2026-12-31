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

The charger and the processor module have hidden pads. JLCPCB fits the charger. The processor needs paste and a hot plate. The radio's edge pads can be soldered with an iron.

To change the voltage limit, change R1: 9.1 k is 4.05 V, 100 k is 4.10 V, 18 k is 4.20 V.

## Wiring the cell

1. Use one 21700 cell with welded tabs. Never solder to the cell itself.
2. Put the + end **towards the board**, so the wire that runs along the cell is the negative one. The can is negative too, so a rubbed wire does no harm. Solder and insulate one tab at a time: red wire on +, black on −.
3. Use 200 mm leads. The wires end in a 2-pin JST PH plug (PHR-2), which goes into J2. Bought leads come in both polarities, so **measure before plugging in**. There is no reverse protection.
4. The cell sits in the printed [`frame-battery`](../Mechanical/tube/README.md). It has no metal contacts.
5. Tape TH1 to the middle of the cell. Use a 10 k, **B 3950** part with a bead up to 2.5 mm and leads of 100 mm. A B 3435 part would allow charging down to about −5 °C. Insulate its leads well: if they touch, the charger can switch the node off until the sun returns.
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

See [`cost.csv`](cost.csv) for what is live and what is estimated.

- **Let JLCPCB fit the small parts** (Economic assembly, ENIG, panel not needed). Buying them apart costs about the same, because parcels up to €150 now pay €3 duty and a €2 fee for each category of part.
- **Solder the two radio modules yourself.** JLCPCB has neither in stock, and the E80 needs its dearer Standard service.
- **Processor module:** E73-2G4M54LP(15) is sold out. The E73-2G4M54LP(10) has the same size, and Ebyte lists the same signal on every pin this board uses. It has 192 KB of memory instead of 256 KB, and 1012 KB of storage instead of 1524 KB. **The repeater firmware fits easily: 34 % of the memory and 21 % of the storage.** See [`Firmware/meshtubo`](../Firmware/meshtubo/README.md). Do not buy the LX versions: they are a different size.
- **Ten boards at once, not five and then five.** Most of the price is fixed fees, so five save only about €16. Splitting the order costs about €97 more. Solder the modules to one board first.
- **Order before mid-January.** Chinese factories close for some days around 6 February 2027.
- **Buying R5 yourself:** C26112 may be sold out at LCSC. C114532 has the same value and size.

Checked on 31 December 2026.

| Buy now | Exact type | How many |
|---|---|---|
| Radio | Ebyte E80-**900M**2212S(LR2021) | **11 ordered** |
| Processor | Ebyte E73-2G4M54**LP**(10) | **11 ordered** |
| Cell | Samsung 50E with U tags. Tags take 1-2 weeks | 10-11 |
| Panel | 6 V, 1.5 W, 165 × 65 mm, up to 3 mm thick | 10-11 |
| Antenna cable | RG178, 50 cm, **IPEX-1** plug on one end. Not IPEX-4, not the thin 1.13 mm cable | 12 |
| Cell lead | JST PH 2.0 mm, 2 pins (PHR-2), 200 mm | 12 |
| Panel lead | JST XH 2.5 mm, 2 pins (XHP-2), 200 mm, wires up to 1.7 mm thick | 12 |
| Thermistor | 10 k 1 %, B 3950, bead up to 2.5 mm, insulated leads of 100 mm | 12 |
| Test adapter | SMA male to U.FL (IPEX-1) **with a pin**, to join the antenna to a NanoVNA | 1 |
| Solder paste | **Sn42Bi58** or Sn42Bi57.6Ag0.4, melts at 138 °C. Not Sn63Pb37. Never mix in leaded solder | 1 syringe |
| Probe | Raspberry Pi Debug Probe, which is also the serial adapter. An ordinary ESP32 board can replace only the serial adapter | 1 |
| For the first node | One 2.5 m bar of 32 mm PN16 pipe, one 8 mm brass or copper tube, 1 kg of PETG, black UV-resistant ties (7.6 × 370 mm and 2.5 mm wide) | 1 set |

**Keeping import charges low.** Parcels from outside the EU worth up to €150 pay €3 duty and a €2 fee, plus VAT, for each type of product, not for each piece. So buy the cells and paste inside the EU, and put the panels, coax, leads and thermistors in one AliExpress basket. Pick "ships from Spain" or another EU country when it costs less than €6 more per type. At JLCPCB choose Global Standard Direct Line, which collects the charges at checkout. DHL, FedEx and UPS can add €15 or more for handling customs.

Buy the rest of the pipe, tube, filament, coating and outdoor cable after the first node works. Two bars of pipe give exactly ten pieces with nothing left for the saw, so buy three.

## Ordering from JLCPCB

The upload files are in [`jlcpcb/`](jlcpcb/). Rebuild them with `python3 jlcpcb.py` after any board change.

1. Upload `MeshTubo-v1.0-gerbers.zip`. Choose 2 layers, 1.6 mm, **green**, 10 pieces, **ENIG**. Economic assembly has ENIG only in green. Turn on "Confirm production file".
2. Turn on PCB Assembly: **Economic**, top side, 10 pieces, and turn on "Confirm parts placement". Expect an X-ray fee of about $16 for the charger, whose pads are hidden.
3. **Ask their support before paying:** "20 x 100 mm board, Economic assembly, no rails, connectors J1 and J2 flush with the edge. Accepted? If you must add rails, please remove them before shipping." Their terms ask for 2.5 mm between parts and the edge, but their Economic page says no rails are needed. J1, J2, J4 and a few small parts are closer than that. If they refuse J1 and J2, leave those two out and solder them yourself: four joints a board, and no file changes.
4. Upload the `bom` and `placements` files. All 18 part types should match. A1, A2, J3 and TH1 are left out on purpose.
5. In the placement preview, turn the board so J1 and J2 are at the top. U1's dot must be lower right, beside the dot on the board. U2 has its three-leg side on the left, U3 on the right. The line on D1 is at K, on the right. The + and − above D1 belong to J1. J1 and J2 open toward the top edge, J4 toward the left edge. Every part must sit centred on its pads. Their web preview is only a guide, so repeat this check on the file they send you to confirm.
6. Put this in the order remarks: "D1: cathode band faces RIGHT, toward K, with J1 and J2 at the top. The + and − above D1 belong to J1."
7. Add a small **stencil** for the processor: `processor-stencil.zip`, 60 × 60 mm, 0.12 mm thick. It prints paste on the module, not on the board.
8. **When the boards arrive**, check that U1's dot is at the lower right on every one. A chip turned half round solders perfectly and passes their X-ray.

KiCad's own placement file has U1, U2, U3, J1 and J2 turned the wrong way for JLCPCB. `jlcpcb.py` corrects them.

The module pads have no paste, so they arrive flat.

## Finishing and testing

You need a multimeter, an adjustable supply with a current limit, a debug probe, 10 k, 2.7 k, 3.9 k, 22 k, 30 k and 43 k resistors, and a 12 Ω 5 W resistor.

**1. Bare boards, no cell.** Do this on all ten, because a board fault is cheapest to find now.

1. Measure SYS, BAT and 3V3 to GND. None may be shorted.
2. Put 10 k in the TH1 holes. Without it the charger thinks the cell is frozen.
3. Feed J1 with 6 V, limited to 100 mA. Expect about 4.5 V on SYS and 3.3 V on 3V3.

**2. Charger and protector, on one board.** Set a second supply to 3.7 V, put the 12 Ω resistor across it to take the charging current, and connect it to J2 as the cell. J2 − is not GND: **use a supply with no earth on its output**, or it bypasses the protector. Raise the J1 limit to 500 mA.

| Test | Good result |
|---|---|
| "Cell" at 3.7 V | Charges with 180-220 mA |
| 4.00 V, then 4.10 V | Still charging, then stopped |
| Down to 2.3 V, J1 off | Protector opens. J1 on and the "cell" above 3 V: it comes back |
| TH1 30 k, then 43 k, then 22 k | Charges, stops, charges again |
| TH1 3.9 k, then 2.7 k | Charges, stops |

Running a real cell flat does not test the protector: the charger cuts the load at 3.0 V, long before the protector's 2.4 V.

**3. Processor.** Its 40 pads are all under the module, so an iron cannot reach them and you cannot see them.

1. Print paste on the underside of the module through the stencil. Lay the module on the board by its printed corners.
2. J1, J2 and TH1 have pins under the board, so let that end hang 20 mm off the hot plate and keep it level.
3. Heat the board to 165-175 °C and hold it over 138 °C for 30-60 s. Do not move it until it is under 100 °C.
4. Set the meter to diode mode, red on GND, and touch every used signal. Expect about 0.4-0.8 V. "Open" is a bad joint. To repair one, add flux and heat the whole board once more.

**4. Radio, by iron.** Solder the edge pads with lead-free wire and look at them with a magnifier. The nine hidden pads are all ground, and eight edge pads are ground too. Then solder J3 and the thermistor.

**5. Program and test.** **Connect the antenna first: the radio transmits 10 seconds after every start.**

1. Power J2 with 3.7 V. J3's 3V3 is only the probe's reference.
2. Load the firmware. With the Raspberry Pi Debug Probe, run `pip install pyocd`, then `pyocd load -t nrf54l build/zephyr/zephyr.hex`. It unlocks a locked new chip by erasing it. `west flash --recover` only works with a J-Link. Not tried on a real board yet.
3. After a minute, `stats-core` must show no errors, and `stats-radio` a noise floor that is not 0. A dead radio gives no other warning.
4. Send and receive packets with another node.

| Measure | Good result |
|---|---|
| Average over a day | 11 mA or less, as the winter study assumes |
| Asleep with a low battery, 3.1 V | 0.1 mA or less |
| Dip on 3V3 while transmitting at 3.7 V | 100 mV or less |
| Transmitting at 3.4 V | No reset, 3V3 stays above 3.0 V |
| Antenna in the pipe, 869.5 MHz | SWR 2 or less |

**6. Real cell.** Check its voltage and the polarity of its plug first. New cells arrive at about 3.4-3.6 V. Stay with the first full charge, on something that does not burn. It needs about 13 hours, and the charger stops every 6, so unplug the panel side for a moment to go on. Stop if it passes 4.10 V or 45 °C.

**7. Coat the board** when everything works. Mask the plugs, the antenna sockets and J3.

**When to go on:** solder the other nine when the first node passes steps 1 to 5. Put a node on a mast after the first one has spent a week outside with no reset, charging every day. Give each of the others two days. For places that are hard to reach, wait for the watchdog.

## Simulated

None of this has been measured yet.

- **Power:** 4 mV lost from cell to regulator, 7 mV to the radio, and a 16 mV dip when transmitting. In a 50 °C pipe the charger slows from 200 to 182 mA.
- **Signals:** no ringing or crosstalk problem at 8 MHz. The clock radiates at least 27 dB under the EN 55032 class B limit. Bus traffic during reception can add noise, so firmware should not poll the radio constantly.
- **Bluetooth:** the area without copper is enough. About 25 dB to spare at 10 m.
- **868 MHz:** leave pads 12 and 15 of the radio open, and never transmit without the antenna. See [the antenna](../Mechanical/tube/README.md#antenna).

- **Winter:** with the 1.5 W panel facing south in open sky, no outage in ten years at eight of nine Spanish sites. Mountains need a grey pipe, and shade needs the 2 W panel. See [`Solar/v1`](../Solar/v1/README.md).

Not simulated: noise inside the modules, transmitter harmonics, static discharge.

## Still open

- **Charger timer.** The charger stops after 6 hours, or 1.5 hours from a flat cell. Firmware must raise P2.08 for a moment to restart it, only when the cell is not hot, cold or full, and keep a limit on repeats so a bad cell is not charged forever. A watchdog must reset the processor if it hangs with P2.08 high. Not written yet. See [`Solar/v1`](../Solar/v1/README.md).
- **Panel size.** There is a printed holder for a 165 × 65 mm panel (1.5 W) and one for 136 × 110 mm (2 W). The 2 W panel copes with much more shade. Measure the panel you buy before you print.

- Firmware for the new charger. The old firmware expects the BQ25186.
- Turn on the firmware's low-battery mode with `set lowbatt on`. It stops repeating below 3.3 V and switches the radio off below 3.2 V. In simulation, transmitting below about 3.1 V trips the charger's cutoff and resets the processor.
- A logged-in JLCPCB quote, and a current panel price.
- Run the firmware on a real LP(10) board. It has only been compiled.
- XB5353A must be tested for recovery from a flat cell, and for radio transmit peaks, on the first board.
