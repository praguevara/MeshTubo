# Simulations

Each folder stands alone, with its scripts, its results and a README. They read the board from [`../board/`](../board/), so they follow the real layout.

| Folder | Question | Answer |
|---|---|---|
| [`solar/`](solar/) | Does it survive the winter? | Yes in open sky at eight of nine Spanish sites, ten years in a row. Mountains need one resistor changed |
| [`antenna/`](antenna/) | Which antenna, and what do posts do to it? | A sleeve dipole gives about 3 dBi. Never tie it to a mast that runs past the antenna |
| [`power/`](power/) | Do supply and heat hold up? | Yes. Stop transmitting below 3.2 V |
| [`signals/`](signals/) | Are the tracks clean, and do they disturb the radio? | Clean. Firmware must not poll the radio while it receives |

Nothing has been measured on a real node yet.

`run.sh` in a folder rebuilds its results. Common needs are KiCad 10 with its Python, and `numpy scipy matplotlib pillow`. Extra tools are named in each script. Large intermediate files are not stored.
