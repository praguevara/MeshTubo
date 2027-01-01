# Power and heat

**The board works as drawn. The one rule is for firmware: stop transmitting when the resting cell is below 3.2 V.** At about 3.05 V a transmission makes the charger cut the cell off, and the processor resets.

![Supply during a transmission](results/transmit-burst.png)

## Results

| Question | Result |
|---|---|
| Copper, cell plug to regulator and back | 33 mΩ, 4 mV |
| Copper, regulator to radio | 62 mΩ, 8 mV |
| Dip at the radio when it transmits, cell at 3.6 V or more | 16 mV, no ringing |
| Radio supply while transmitting at −5 °C, cell at 3.4 / 3.2 V | 3.24 / 3.03 V. The radio keeps 22 dBm down to 2.2 V |
| Lowest cell voltage for a full transmission | 3.04 V warm, 3.05 V at −5 °C, 3.06 V if the radio draws 30 % more |
| Supply impedance at the radio | Under 0.43 Ω up to 19 MHz |
| Peak at the charger when the panel is plugged in | 6.9 V, or 8.6 V from a stiff 6 V supply. The limit is 25 V |
| Fuse when the cell is plugged in | Takes 0.0005 A²s. It melts at 0.41 |
| Charger chip, 25 °C, full sun, cell at 3.7 V | 97 °C |
| Charger chip, 50 °C in the tube, cell at 3.7 V | Would pass 100 °C, so it slows itself from 200 to 180 mA |
| Regulator, diode and radio, same case | 79, 83 and 60 °C |

![Board temperature](results/board-temperature.png)

**The fuse is the 2 A version.** The 1 A one has 490 mΩ instead of 132, more than everything else in the path together.

![Resistance between the cell and the radio](results/resistance.png)

## Empty cell at night

The charger cuts the cell off at 3.0 V. The node resets once and then stays off until the sun returns. It does not switch on and off. If firmware stops transmitting at 3.2 V there is no reset at all.

## Faults

| Fault | What happens |
|---|---|
| Panel shorted | The diode blocks the cell. Harmless |
| Cell plugged in with the panel connected | At most about 6 A for microseconds. Harmless |
| 3.3 V shorted at night | The regulator limits itself to 160 mA and about 120 °C. It survives, and the fuse does not blow |
| 3.3 V shorted on a hot day | The regulator reaches its 165 °C shutdown and cycles. Too hot to touch |

## Checks on the method

| Check | Simulated | By hand |
|---|---:|---:|
| Copper strip, 20 × 1 mm | 10.951 mΩ | 10.951 mΩ |
| Track inductance | 0.667 nH/mm | 0.694 nH/mm |
| One capacitor, resonance | 1.462 MHz | 1.460 MHz |
| Heated copper strip | 36.2 °C | 34.2 °C |
| Undamped plug-in | 11.8 V | 12.0 V |

## Assumptions

- Radio 105 mA at 22 dBm from the LR2021 datasheet, plus 15 %. Processor 10 mA. **Measure the transmit current on the first board.**
- Cell 35 mΩ warm and 120 mΩ at −5 °C. Wires and plug 60 mΩ.
- Panel 7.2 V open, 6.0 V at 333 mA, 0.36 A shorted.
- Air in the tube takes 10 W/m²K from each face. With 7 or 13 instead, the hottest case moves by +13 or −8 °C. This is the largest doubt in the heat results.

Not simulated: solder voids under the charger, sun directly on the board, ageing, and how the real protector behaves.

## Run it

`./run.sh` takes about ten minutes and writes [`results/log.txt`](results/log.txt). It needs KiCad 10's Python, ngspice, and `numpy scipy pyamg matplotlib pillow`.

| Script | Job |
|---|---|
| `geom.py` | Reads the copper from the board file |
| `dcdrop.py`, `tline.py`, `pdn.py` | Resistance, inductance, supply impedance |
| `tran.py`, `slow.py` | Transmissions and plug-in, empty cell |
| `thermal.py`, `throttle.py` | Temperature, and how far the charger slows down |
| `plots.py` | Pictures |

Datasheets: [LR2021](https://components101.com/sites/default/files/2026-08/LR20xx-Datasheet-.pdf), [TPS7A20](https://www.ti.com/lit/ds/symlink/tps7a20.pdf), [JFC1206 fuse](https://atta.szlcsc.com/upload/public/pdf/source/20260512/88318F822230175D9FD69789FAA123A3.pdf), [Samsung 50E](https://shop.aceongroup.com/cdn/shop/files/RLII-CSI-1618_Samsung_50E_DATASHEET.pdf), [CL21A106 capacitor](https://store.comet.bg/download-file.php?id=10367), [SS14](https://www.vishay.com/docs/88746/ss12.pdf).
