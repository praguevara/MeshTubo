# Winter check for the v1.0 board

Ten winters (November to February, 2015 to 2024) of hourly ERA5 weather, in one-minute steps. Run `python3 winter.py`. It needs numpy, pandas, pvlib and a C compiler, and downloads missing weather from Open-Meteo ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). All cases are in [`results.csv`](results.csv).

**The 165 × 65 mm panel is 1.5 W.** Facing south in open sky it had no outage at eight of nine sites, tilted or flat against the pipe. The standard mount is flat. This table is for a panel tilted at 60°. Each cell shows winters with an outage out of ten.

| Site | 1.5 W open sky | 1.5 W half the light | 2 W open sky | 2 W half the light |
|---|---|---|---|---|
| Valencia, Barcelona, Sevilla, Lleida | 0 | 0 | 0 | 0 |
| Madrid | 0 | 0 | 0 | 0 |
| A Coruña | 0 | 7 | 0 | 0 |
| Lugo | 0 | 7 | 0 | 2 |
| Burgos | 0 | 5 | 0 | 1 |
| Navacerrada (mountain) | 1 | 10 | 1 | 5 |

- **Flat against the pipe, the standard mount:** the same as tilted in open sky. With half the light, winters with an outage are 1 in Lleida, 2 in Sevilla, 3 in Valencia and Barcelona, 7 in Madrid and 10 in the north and the mountains. Use the tilted bracket there.
- **1 W panel:** no outage in open sky in the south, the east and Madrid. It fails everywhere with half the light.
- **Charger timer:** the BQ25185 stops after 6 hours of charging, or 1.5 hours from a flat cell, until night. Weak light uses that time up. If firmware could restart it, 1.5 W at a third of the light in Valencia would go from 7 bad winters to 0. Facing west in open sky would go from 9 to 0. The board now has CE on P2.08 for this. The firmware is not written yet.
- **Cold hills:** R3 is 100k, so charging stops near −1.3 °C and restarts near 3.8 °C. The worst parts would stop near −3.6 °C, below the 0 °C limit in most cell datasheets.
- **Mountains:** use grey pipe. It keeps Navacerrada above 40 % in open sky.
- **Hot sites:** keep the pipe white. Grey raises the hottest cell in Sevilla from 48 to 59 °C.
- **Direction:** south-east and south-west are fine in open sky. North does not work.

## Assumptions

Panel at 60° unless a case says flat (vertical), giving 67.5 % of its rating. 8 mA receiving plus 3 mA average for transmitting (about 3 % of the time). 4900 mAh cell. Charger rules from the BQ25185 datasheet. "Half the light" removes half of all light, direct and diffuse. Transmitting stops below 3.2 V, which the firmware does not do yet. An outage is any winter with more than half an hour without transmitting.

Checked against `../screen.c` with matching settings: total charge agrees within 0.4 %. Not included: snow or ice on the panel, valley fog, and nearby buildings. The receive current is from datasheets and has not been measured.
