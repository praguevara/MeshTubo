# Board

20 × 100 mm, two layers, parts on one side. Open `MeshTubo.kicad_pro` in KiCad 10, or read [`schematic.pdf`](schematic.pdf).

![Front of the board](../renders/board.jpg)

The picture shows the LP(15) processor module, which looks the same as the LP(10).

| Block | Part | Notes |
|---|---|---|
| Charger | BQ25185 | R1 sets 4.05 V and [can be changed](#change-the-charge-limit). R2 sets 200 mA. It works without firmware, because R8 holds it on |
| Temperature limits | Thermistor TH1, with R3 beside it | Charging stops near 2 °C and restarts near 7 °C, to keep the cell from charging in frost. It stops again near 54 °C, above the 45 °C that Samsung allows. At 200 mA and 4.05 V we accept that. [R3 can be changed](#change-the-cold-limit) |
| Protection | XB5353A and a 2 A fuse | Cuts off at 4.30 V, 2.4 V, 3 A or a short. Nothing protects against a reversed cell |
| Supply | TPS7A2033 | 3.3 V, 300 mA |
| Processor | E73-2G4M54LP(10), nRF54L10 | The LP(15) has the same pads and also fits |
| Radio | E80-900M2212S, LR2021 | Antenna on the module's IPEX-1 socket marked 868. Leave the 2.4 GHz socket empty |

## Change the charge limit

Charging stops at 4.05 V, so that the cell ages slowly. For more capacity, replace R1 (0805, 1 %). Nothing else changes.

| R1 | Charging stops at | |
|---|---|---|
| **9.1 k** | **4.05 V** | As supplied |
| 130 k | 4.10 V | 100 k also works |
| 18 k | 4.20 V | Full capacity. The most this cell allows |

Use only these values: others set limits for different cells, up to 4.40 V. The three values are printed on the back of the board. Tick the one you fit.

## Change the cold limit

Samsung allows charging from 0 °C. R3 stops a typical board at 2.1 °C. If every part is at its worst limit, it is −0.3 °C. The ranges below allow for that. On mountains and cold plateaus, such as Burgos, that [costs too much charge](../simulations/solar/), so replace R3 (0805, 1 %) there:

| R3 | Charging stops at | Restarts at | |
|---|---|---|---|
| **220 k** | **2.1 °C** (−0.3 to 4.4) | **6.6 °C** | As supplied |
| 100 k | −1.3 °C (−4.1 to 1.4) | 3.8 °C | For cold places. Below Samsung's limit, but at only 200 mA |

## Connectors

| Socket | Plug | Pins |
|---|---|---|
| J1 panel | JST XH, 2 pins | + and −, printed on the board |
| J2 cell | JST PH, 2 pins | + and −, printed on the board |
| J3 programming | 1 × 7, 2.54 mm | 3V3, GND, RST, TX, RX, DIO, CLK. Signals are 3.3 V |
| J4 sensors | JST SH, 4 pins, Qwiic order | GND, 3V3, SDA, SCL. The sensor must bring its own pull-ups |
| TH1 | Two holes | 10 k thermistor, B 3950, either way round |

Power the board from the cell while programming. J3's 3V3 is an output: a J-Link uses it to read the voltage, and a Raspberry Pi Debug Probe does not need it.

## Processor pins

| Signal | Pin | Signal | Pin |
|---|---|---|---|
| Radio chip select | P1.12 | Charger off when high | P2.08 |
| Radio clock | P1.11 | Charger status 1, 2 | P1.14, P2.01 |
| Radio data out, in | P1.10, P1.09 | Cell voltage, one third | P1.04 |
| Radio busy | P1.13 | Sensor SDA, SCL | P1.02, P1.03 |
| Radio interrupt (DIO8) | P1.07 | Serial TX, RX | P1.05, P1.06 |
| Radio reset | P1.08 | | |

## Files

| File | What it is |
|---|---|
| `MeshTubo.kicad_*` | The project |
| `MeshTubo.pretty/`, `Models/` | Footprints and 3D shapes. The JST shapes come from KiCad's library (CC BY-SA 4.0 with its design exception) |
| [`parts.csv`](parts.csv) | Parts, with LCSC codes |
| [`order/`](order/) | Upload files for the factory |
| [`checks/`](checks/) | Results of the last check |

## Check it

```sh
./check.sh
```

Run it after every change. It runs KiCad's rules, reads the factory plots back, compares all 165 pads with the schematic, and exports the schematic again. The current files pass with no errors or warnings. It needs KiCad 10, poppler, and Python with `sexpdata`, `shapely` and `gerbonara`.

The module footprints were compared with Ebyte's own drawings. The [simulations](../simulations/) cover heat, supply and signals.
