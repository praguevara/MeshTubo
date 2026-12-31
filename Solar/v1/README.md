# Winter check for the v1.0 board

Ten winters (November to February, 2015 to 2024) of hourly ERA5 weather, in one-minute steps. Run `python3 winter.py`. It needs numpy, pandas, pvlib and a C compiler, and downloads missing weather from Open-Meteo ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). All cases are in [`results.csv`](results.csv).

**Full sun facing south: nine sites were tried and only the mountain site (Navacerrada) had an outage.** Each cell shows winters with an outage out of ten, then the lowest charge reached.

| Site | Open sky | Half the light | A third of the light |
|---|---|---|---|
| Valencia, Barcelona, Sevilla, Lleida | 0, 70 % or more | 0, 63 % or more | 0, 39 % or more |
| Madrid | 0, 71 % | 0, 32 % | 1 |
| A Coruña | 0, 65 % | 0, 12 % | 8 |
| Lugo | 0, 47 % | 3 | 9 |
| Burgos | 0, 40 % | 1 | 10 |
| Navacerrada | 1 | 10 | 10 |

- **Cold hills:** the charger stops near 1 °C and only restarts near 5.6 °C. A grey pipe instead of white, or R3 at 100k instead of 150k, fixes most of this. Both together leave Navacerrada at 45 % or more in open sky. With R3 at 100k charging stops near −1.3 °C and restarts near 3.8 °C. The worst parts would stop near −3.6 °C, below the 0 °C limit in most cell datasheets.
- **Hot sites:** keep the pipe white. Grey raises the hottest cell in Sevilla from 48 to 59 °C.
- **Shade:** a 3 W panel is the fix. It does not fit the present bracket design unchanged.
- **Direction:** south-east is fine. North does not work.

## Assumptions

2 W panel at 60°, giving 67.5 % of its rating. 8 mA receiving plus 3 mA average for transmitting (about 3 % of the time). 4900 mAh cell. Charger rules from the BQ25185 datasheet. "Half the light" removes half of all light, direct and diffuse. Transmitting stops below 3.2 V, which the firmware does not do yet. An outage is any winter with more than half an hour without transmitting.

Checked against `../screen.c` with matching settings: total charge agrees within 0.4 %. Not included: snow or ice on the panel, valley fog, and nearby buildings. The receive current is from datasheets and has not been measured.
