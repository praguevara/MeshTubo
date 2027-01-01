# Soldering and testing the board

You need a multimeter, an adjustable supply with a current limit, a [debug probe](buying.md), resistors of 2.7 k, 3.9 k, 10 k, 22 k, 30 k and 43 k, and one of 12 Ω, 5 W.

## 1. Bare boards, no cell

Do this on every board. A board fault is cheapest to find now.

1. Check that U1's dot is at the lower right with J1 and J2 at the top. A chip turned half round solders perfectly and passes an X-ray.
2. Measure SYS, BAT and 3V3 to GND. None may be shorted.
3. Put 10 k in the TH1 holes. Without it the charger thinks the cell is frozen.
4. Feed J1 with 6 V, limited to 100 mA. Expect about 4.5 V on SYS and 3.3 V on 3V3.

## 2. Charger and protector, on the first board

Set a second supply to 3.7 V, put the 12 Ω resistor across it to take the charging current, and connect it to J2 as the cell. J2 − is not GND: **use a supply with no earth on its output**, or it bypasses the protector. Raise the J1 limit to 500 mA.

| Test | Good result |
|---|---|
| "Cell" at 3.7 V | Charges with 180-220 mA |
| 4.00 V, then 4.10 V | Still charging, then stopped |
| Down to 2.3 V, J1 off | The protector opens. With J1 on and the "cell" above 3 V, it comes back |
| TH1 30 k, then 43 k, then 22 k | Charges, stops, charges again |
| TH1 3.9 k, then 2.7 k | Charges, stops |

Running a real cell flat does not test the protector: the charger cuts the load at 3.0 V, long before the protector's 2.4 V.

These are for the 4.05 V limit. If you [changed R1](../board/#change-the-charge-limit), test 0.05 V below and above your own limit.

## 3. Processor, on the hot plate

Its 40 pads are all under the module, so an iron cannot reach them and you cannot see them.

1. Print paste on the **underside of the module** through the stencil. Lay the module on the board by its printed corners.
2. J1, J2 and TH1 have pins under the board, so let that end hang 20 mm off the hot plate and keep it level.
3. Heat the board to 165-175 °C and hold it over 138 °C for 30-60 s. Do not move it until it is under 100 °C.
4. Set the meter to diode mode, red on GND, and touch every used signal. Expect about 0.4-0.8 V. "Open" is a bad joint: add flux and heat the whole board once more.

## 4. Radio, by iron

Solder the edge pads with lead-free wire and look at them with a magnifier. The nine hidden pads are all ground, and eight edge pads are ground too. Take the 10 k out of TH1. Then solder J3 and the thermistor.

## 5. Program and test

**Connect the antenna first: the radio transmits 10 seconds after every start.**

1. Power J2 with 3.7 V, + on the pin marked +.
2. [Load the firmware](../firmware/#load-it).
3. After a minute, `stats-core` must show no errors, and `stats-radio` a noise floor that is not 0. A dead radio gives no other warning.
4. Send and receive packets with another node.

| Measure | Good result |
|---|---|
| Average current over a day | 11 mA or less |
| Asleep with a low battery, 3.1 V | 0.1 mA or less |
| Dip on 3V3 while transmitting, cell at 3.7 V | 100 mV or less |
| Transmitting with the cell at 3.4 V | No reset, 3V3 stays above 3.0 V |
| Antenna in the pipe, 869.5 MHz | SWR 2 or less |

## 6. Real cell

[Wire the cell](assembly.md#wire-the-cell) and check its voltage and polarity. New cells arrive at about 3.4-3.6 V. Stay with the first full charge, on something that does not burn. It takes about 13 hours, and the charger stops every 6, so unplug the panel side for a moment to go on. Stop if the cell passes 4.10 V (or 0.05 V over your limit, if you changed R1) or 45 °C.

## 7. Coat the board

When everything works, spray it with acrylic coating. Mask the plugs, the antenna sockets and J3.

## When to go on

Solder the other boards when the first one passes steps 1 to 5. Put nodes on masts after the first has spent a week outside with no reset, charging every day. Give each of the others two days.
