# Antenna

**A sleeve dipole at the top of the pipe gives about 3 dBi and covers all directions.** Sizes and how to make it are in [`antenna/`](../../antenna/).

## Which antenna

Average gain at the horizon, with mismatch, the 1.5 W panel and a 40 mm post that ends 210 mm above the bottom of the pipe:

| Antenna or mistake | openEMS | NEC2 | Weakest direction |
|---|---:|---:|---:|
| **Sleeve dipole, top of the pipe** | 2.2 dBi | 3.0 dBi | 1.5 to 1.7 dBi |
| Wire dipole, top of the pipe | 2.5 | 2.5 | 1.0 to 1.8 |
| J-pole | 0.8 | 0.9 | −0.3 to 0 |
| Sleeve dipole, 20 mm above the board | 0.7 | −0.7 | −3.0 to 0 |
| Braid folded tight on the coax | −1.8 | not possible | −2.8 |
| Stripped coax, no sleeve, at the top | −3.0 | −0.3 | −4 to −5 |
| Stripped coax, 130 mm above the board | **−10.7** | −9.8 | −15 to −20 |

![Gain against the position of the antenna](results/antenna-position.png)

The wire dipole works as well, but forgives less: a lower wire 6-8 mm short costs 2-4 dB. With stripped coax the board and the wires become half of the antenna, so its height matters a lot.

- **Bandwidth:** the reflection stays below −10 dB from about 815 to 885 MHz.
- **Pipe:** PVC lowers the frequency by about 1.2 % and adds almost no loss.
- **Panel:** changes the average by about 0.2 dB.
- **Cable:** 300 mm of thin coax loses roughly 0.3-0.7 dB more, which the tables leave out.

## Metal posts

1.5 W panel in its holder, 40 mm post, fast wire model. The 2 W panel gives nearly the same.

| Post | SWR | Average | Weakest direction |
|---|---:|---:|---:|
| None | 1.5 | 2.9 dBi | 2.1 dBi |
| Tied to it, ends at 215 mm | 1.5 | 2.9 | 1.7 |
| Tied to it, ends at 240 mm | 1.5 | 3.2 | 2.5 |
| Tied to it, ends at 270 mm | 1.5 | 2.6 | 2.1 |
| Tied to it, ends at 300 mm | 1.6 | 2.0 | 1.2 |
| **Tied to it, runs past the antenna** | **4.6** | 0.8 | **−12** |
| Past the antenna, on 40 mm standoffs | 1.7 | 2.9 | −3.3, behind the mast |

Heights are above the bottom of the pipe. All cases are in [`posts.json`](results/posts.json).

![Gain around the horizon](results/horizon.png)

The next picture is a sweep without the holder, for several distances to the post:

![Weakest direction against post height](results/post-height.png)

## Bluetooth

| Case | Lost |
|---|---:|
| Module on a larger test board | 2.5 dB |
| This board | 2.8 dB |
| This board in the pipe with the cell | 6.1 dB |
| Same, with the 868 cable close to the Bluetooth antenna | 7.7 dB |
| With copper under the antenna | 29 dB |

The area without copper is enough. At 10 m in the open about 25 dB is spare. Do not loop spare cable over it.

![Bluetooth loss](results/bluetooth.png)

## Checks on the method

| Check | Result | Expected |
|---|---:|---:|
| Dipole in free space | 2.21 dBi | 2.15 dBi |
| Same, resonance | 840 MHz | 852 MHz in NEC2 |
| Three-element Yagi, NBS Technical Note 688 | 9.26 dBi | 9.25 dBi |
| Sleeve dipole, finer mesh | 2.59 dBi | 2.62 dBi on the normal mesh |

Gain is good to about ±1 dB. With the antenna low in the pipe the two programs differ by up to 3 dB in the weakest direction.

## Assumptions

- openEMS includes the PVC. NEC2 does not, and is used for the sweeps.
- The board is one metal sheet, the coax a 2 mm conductor and the cell a cylinder. Bluetooth uses the board's real copper.
- The Bluetooth antenna's shape was read from Ebyte's drawing and lengthened by 0.8 mm to resonate near 2.45 GHz. Trust the comparisons more than the absolute numbers.

Not simulated: the ground, trees, a wet pipe, the printed parts and guy wires. Tuning with a NanoVNA settles the length.

## Run it

`./run.sh` takes about 45 minutes. It needs KiCad 10's Python, [openEMS](https://www.openems.de/), and `numpy matplotlib shapely PyNEC`. For the fast part alone, run `sweep.py`, `post.py` and `plots.py`.

| Script | Job |
|---|---|
| `fullwave.py`, `cases.py` | openEMS model, and its cases |
| `wires.py`, `sweep.py`, `post.py` | NEC2 model, positions, posts and panels |
| `copper.py`, `bluetooth.py` | Board copper, and Bluetooth |
| `plots.py` | Pictures |
