# Printed parts

A pull-out frame, caps and mounts for a 32 mm PVC **pressure** pipe (PN16, 2.4 mm wall, 27.2 mm inside). **Drainage pipe does not work:** it is only 26 mm inside. Everything clicks or ties together, with no screws.

![The frame, together and apart](../renders/figure-frame.jpg)

STL files are in [`print/`](print/), already turned the right way up. No part needs supports.

## What to print for one node

| Part | Weight | Walls and infill | Brim |
|---|---:|---|---|
| `frame-battery` | 10 g | 4 walls, 100 % | 5 mm, outside only |
| `frame-tray` | 15 g | 4 walls, 100 % | 5 mm, outside only |
| `frame-mast` | 10 g | 3 walls, 15 % | Only at the four corners |
| `frame-ring`, two | 1 g each | 3 walls, 100 % | None |
| `frame-tipring` | 1 g | 3 walls, 100 % | None |
| `cap-bottom` | 17 g | 4 walls, 15 % | None |
| `cap-top-plain` | 13 g | 4 walls, 15 % | None |
| `panel-holder-165x65` | 71 g | 4 walls, 15 % | 5 mm |

That is about 140 g. Once per batch, print the `test-ring` (8 g), which is also the drill guide.

**Optional parts**

| Part | Use |
|---|---|
| `standoff`, two (30 g each, 5 walls, 15 %) | Only for a tall metal mast |
| `panel-holder-136x110` | For a 2 W panel, in shade. For other sizes set `panel_l` and `panel_w` in `Tube.scad` |
| `cap-top-sma`, `cap-top-n` | Top caps with a hole for an outside antenna |
| `holder-18650`, `holder-21700`, `holder-pouch` | Hold other cells, without the frame. The board and antenna then need foam. The pouch needs a 530 mm pipe |

## Settings

Black **PETG**, dried first. Choose one with strong layers. Do not use carbon-fibre PETG near the antenna. ASA lasts longer in strong sun, so it is a little better for the bottom cap.

0.4 mm nozzle, 0.2 mm layers, 235-245 °C, bed at 80 °C, little fan, outer walls at 25-30 mm/s, elephant-foot compensation 0.2 mm.

## Print these first

1. `test-ring`: slides on the pipe with little play. If not, change `cap_id` in `Tube.scad`.
2. One `frame-ring`: slides on the 8 mm tube and into the pipe. If not, change the 7.9 in `ring()` or `rr` in `Frame.scad`.
3. `frame-battery` and `frame-tray`: click them together and open them about ten times. If the fingers are too tight or loose in the pipe, change `reach` in `Frame.scad`.

Then follow the [assembly guide](../docs/assembly.md).

## Check and rebuild

```sh
python3 check.py       # exports the caps, holders and standoff, and checks them on several pipes, cells and posts
python3 frame_fit.py   # exports the frame and checks it with the real board, allowing for printing error
python3 fit.py         # checks the board, plugs and cables in the pipe
```

They need OpenSCAD, KiCad 10 and Python with `trimesh`, `manifold3d`, `networkx` and `scipy`. All fits pass. They check shape only.

By calculation, the highest stress is about 14 MPa in the cap snaps and 18 MPa in the spring fingers. PETG data sheets give 13 to 29 MPa between printed layers, which is why the layers matter. No part has been printed, loaded or left outdoors yet.

## Credit

The layout follows [Karman's Tube Solar](https://meshtastic.es/docs/guias-diy/guia-tubo-solar-karman/) by Carlos Sancho ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)). The shapes are new.
