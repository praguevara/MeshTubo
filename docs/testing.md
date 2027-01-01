# Soldering and testing the board

You need a multimeter, a [debug probe](buying.md), and resistors of 2.7 k, 10 k and 43 k, and one of 12 Ω, 5 W. **You do not need a bench supply:** the solar panel does the job. It cannot give more than about 250 mA, so a fault does little harm.

## 1. Bare boards, no cell

Do this on every board. A board fault is cheapest to find now.

1. Check that U1's dot is at the lower right with J1 and J2 at the top. A chip turned half round solders perfectly and passes an X-ray.
2. Measure SYS, BAT and 3V3 to GND. None may be shorted.
3. Put 10 k in the TH1 holes. Without it the charger thinks the cell is frozen.
4. Check the + and − of the panel plug, connect it to J1 and put the panel in the sun. Expect about 4.5 V on SYS and 3.3 V on 3V3.
5. Measure from J2 + to GND. With no cell the voltage can move up and down, but it must **never pass 4.10 V**. Above that, R1 is wrong: do not connect a cell.

**No sun?** Use a 5 V USB charger with a 47 Ω, 1 W resistor in series with +. This is only for this step.

## 2. Cell and charger, on the first board

[Wire the cell](assembly.md#wire-the-cell) and check its voltage and polarity. New cells arrive at about 3.4-3.6 V.

1. Connect the cell to J2 **through the 12 Ω resistor** the first time. Then a short can draw only 0.3 A. If 3V3 is dead, connect the panel for a moment, because the protector starts asleep.
2. 3V3 must read 3.3 V and the resistor must stay cold. Take the resistor out and connect the cell directly.
3. Put the meter in series with the cell's + wire, on its 10 A range, and the panel in full sun.

| Test | Good result |
|---|---|
| Panel in full sun, 10 k in TH1 | Charges with 180-220 mA. Less means less sun |
| 43 k in TH1, as if freezing | Charging stops |
| 2.7 k in TH1, as if too hot | Charging stops |
| 10 k again | Charges again |

Then **stay with the first full charge**, on something that does not burn. Watch the cell voltage: charging must end near 4.05 V. It takes about 13 hours of charging, which is several days of sun. A 5 V USB charger on J1, now without the 47 Ω resistor, does it in one go: check + and − first. The charger stops every 6 hours, so unplug the source for a moment to go on. Stop if the cell passes 4.10 V or 45 °C.

If you [changed R1](../board/#change-the-charge-limit), stop at 4.15 V for the 4.10 V limit, here and in step 1. For the 4.20 V limit, stop at 4.22 V, because the cell allows no more than 4.20 V.

**Not tested this way:** the protector's own cut-off at 2.4 V. It is a second safety, because the charger already cuts the load at 3.0 V. To test it you need an adjustable supply with no earth on its output, in place of the cell.

## 3. Processor, on the hot plate

**Unplug the cell and the panel first.** Its 40 pads are all under the module, so an iron cannot reach them and you cannot see them.

1. Print paste on the **underside of the module** through the stencil. Lay the module on the board by its printed corners.
2. J1, J2 and TH1 have pins under the board, so let that end hang 20 mm off the hot plate and keep it level.
3. Heat the board to 165-175 °C and hold it over 138 °C for 30-60 s. Do not move it until it is under 100 °C.
4. Set the meter to diode mode, red on GND, and touch every used signal. Expect about 0.4-0.8 V. "Open" is a bad joint: add flux and heat the whole board once more.

## 4. Radio, by iron

Solder the edge pads with lead-free wire and look at them with a magnifier. The nine hidden pads are all ground, and eight edge pads are ground too. Take the 10 k out of TH1. Then solder J3 and the thermistor.

## 5. Program and test

**Connect the antenna first: the radio transmits 10 seconds after every start.**

1. Plug in the cell.
2. [Load the firmware](../firmware/#load-it).
3. After a minute, `stats-core` must show no errors, and `stats-radio` a noise floor that is not 0. A dead radio gives no other warning.
4. Send and receive packets with another node.

| Measure | Good result |
|---|---|
| Average current, meter in series with the cell | 11 mA or less |
| Asleep with a low battery, 3.1 V. Only when the cell gets there | 0.1 mA or less |
| Dip on 3V3 while transmitting, cell at 3.7 V. Only if you have an oscilloscope | 100 mV or less |
| Transmitting with the cell at 3.4 V. Only when the cell gets there | No reset |
| Antenna in the pipe, 869.5 MHz | SWR 2 or less |

## 6. Coat the board

When everything works, spray it with acrylic coating. Mask the plugs, the antenna sockets and J3.

## When to go on

Solder the other boards when the first one passes steps 1 to 5. They need only steps 1, 3, 4 and 5. Put nodes on masts after the first has spent a week outside with no reset, charging every day. Give each of the others two days.
