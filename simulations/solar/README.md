# Sun and battery

**With the 1.5 W panel facing south in open sky, the node ran through ten years without an outage at eight of nine Spanish sites.** Navacerrada, on a mountain, ran out every winter, because the cell is too cold to charge. There, change one resistor and use grey pipe.

The model runs hourly ERA5 weather from 2015 to 2025 in one-minute steps, with the charger's real rules.

## How far the panel should lean

**The holder leans the panel 15° off upright, facing south.** Years with an outage out of ten, worst site in each row:

| Site | Panel | Lean | Open sky | 70 % light | 60 % light | 50 % light | 40 % light | 35 % light |
|---|---|---|---|---|---|---|---|---|
| Madrid | 1.5 W | 0° | 0 | 0 | 0 | 10 | 10 | 10 |
| Madrid | 1.5 W | 15° | 0 | 0 | 0 | 1 | 10 | 10 |
| Madrid | 1.5 W | 30° | 0 | 0 | 0 | 1 | 9 | 10 |
| Madrid | 2 W | 15° | 0 | 0 | 0 | 0 | 0 | 1 |
| Lleida, Barcelona, Valencia, Sevilla | 1.5 W | 0° | 0 | 0 | 1 | 10 | 10 | 10 |
| Lleida, Barcelona, Valencia, Sevilla | 1.5 W | 15° | 0 | 0 | 0 | 0 | 10 | 10 |
| Lleida, Barcelona, Valencia, Sevilla | 1.5 W | 30° | 0 | 0 | 0 | 0 | 0 | 10 |
| Lleida, Barcelona, Valencia, Sevilla | 2 W | 15° | 0 | 0 | 0 | 0 | 0 | 0 |
| A Coruña, Lugo, Burgos | 1.5 W | 0° | 0 | 6 | 9 | 10 | 10 | 10 |
| A Coruña, Lugo, Burgos | 1.5 W | 15° | 0 | 3 | 6 | 10 | 10 | 10 |
| A Coruña, Lugo, Burgos | 1.5 W | 30° | 0 | 3 | 6 | 10 | 10 | 10 |
| A Coruña, Lugo, Burgos | 2 W | 15° | 0 | 1 | 1 | 5 | 9 | 10 |
| Navacerrada (mountain) | 1.5 W | 0° | 10 | 10 | 10 | 10 | 10 | 10 |
| Navacerrada (mountain) | 1.5 W | 15° | 10 | 10 | 10 | 10 | 10 | 10 |
| Navacerrada (mountain) | 1.5 W | 30° | 10 | 10 | 10 | 10 | 10 | 10 |
| Navacerrada (mountain) | 2 W | 15° | 5 | 10 | 10 | 10 | 10 | 10 |

- **Upright (0°) is not good enough.** With half the light it runs out at every site every year, mostly in summer, when the sun is high.
- **15° is enough.** With half the light or more it does as well as 30°, or within one year. Leaning 30° helps only with about 40 % of the light.
- **In shade, a 2 W panel helps far more than more lean.** In the south and the east it copes with 35 % of the light, and in Madrid with 40 %.
- **The north needs more light:** 80 % with 1.5 W, or 60 % with 2 W. Burgos had one bad year even then.
- **South-west:** fine in open sky. Madrid with half the light goes from 1 to 4 bad years with 1.5 W.
- **Mountains and cold plateaus:** [fit 100 k as R3](../../board/#change-the-cold-limit) and, on mountains, use grey pipe. In open sky, Navacerrada goes from 10 bad years to 1 with 100 k, and to none with grey pipe as well. The lowest charge in Burgos goes from 10 to 58 %.
- **Hot sites:** keep the pipe white. Grey raises the hottest cell in Sevilla from 48 to 59 °C.
- **Charger timer:** the BQ25185 stops after 6 hours of charging, or 1.5 hours from a flat cell, until night. If firmware restarted it, 1.5 W leaning 15° in Valencia with 40 % of the light would go from 10 bad years to 0. The board is wired for this, but [the firmware](../../firmware/#what-it-does-not-do-yet) does not do it yet.
- **Frost:** with R3 at 220 k, charging stops near 2.1 °C and restarts near 6.6 °C. With every part at its worst limit it would stop at −0.3 °C. The cell's datasheet asks for 0 °C. In the south and the east this costs almost nothing.

## Assumptions

The panel gives 67.5 % of its rating. In `winter.py` it leans 30° (`tilted`) unless a case says `flat`, which is upright. 8 mA receiving plus 3 mA average for transmitting (about 3 % of the time). 4900 mAh cell. Charger rules from the BQ25185 datasheet. "Half the light" removes half of all light, direct and diffuse. Transmitting stops below 3.2 V, as with [`set lowbatt on`](../../docs/settings.md). An outage is any year or winter with more than half an hour without transmitting.

A second, simpler model with matching settings agreed on the total charge within 0.4 %. Not included: snow or ice on the panel, valley fog, and nearby buildings. The receive current is from datasheets and has not been measured.

## Run it

```sh
python3 year.py      # every month, by lean and shade: year.csv
python3 winter.py    # November to February, with more cases: results.csv
```

Each takes a few minutes. They need `numpy pandas pvlib` and a C compiler. Three sites are in `inputs/`, and the other six are downloaded once from Open-Meteo.

| File | What it does |
|---|---|
| `model.c` | Cell, charger and temperature, minute by minute |
| `weather.py` | Weather download and site list |
| `pvc.py`, `thermal.h` | Sun and wind on the pipe |

Weather data: [Open-Meteo](https://open-meteo.com/), ERA5, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
