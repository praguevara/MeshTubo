# Solar tube parts

![Assembly, cutaway and battery holder](tube.png)

Printed bracket, battery holder and caps for a 32 mm PVC pressure pipe. **Prototype: nothing here has been printed, load tested or left outdoors yet.**

The layout follows [Karman's Tube Solar](https://meshtastic.es/docs/guias-diy/guia-tubo-solar-karman/) by Carlos Sancho (CC BY-SA 4.0). The geometry is new.

| Part | Solid PETG | Notes |
|---|---:|---|
| `bracket` | 102 g | 165 × 65 × 3 mm panel at 60°. Posts 25-65 mm round or 40 mm square |
| `holder-18650` | 9 g | Bare, tabbed or wired cells up to 18.9 × 70 mm |
| `holder-21700` | 8 g | Up to 21.7 × 73.5 mm |
| `holder-pouch` | 18 g | Up to 25 × 5 × 102 mm |
| `cap-bottom` | 13 g | Vented floor |
| `cap-top-*` | 13-14 g | Plain, SMA or N. A bought PVC cap replaces the plain one |

Print one bracket, one holder and two caps: about 137 g, or €2.60 at €18.99/kg.

## Print

Print `test-ring.stl` first. It should slide on the pipe with little play. If not, change `cap_id` and `sleeve_id` in `Tube.scad`.

Use PETG or ASA in the orientation supplied. The model is drawn to print without supports, but no slicer or printer has confirmed it. The bracket needs a 70 × 146 mm bed area and 150 mm of height.

## Assemble

1. Slide the bracket on, 20 mm above the bottom of the pipe. Tighten a hose clamp up to 12 mm wide around the slit collar.
2. With the pipe empty, drill the cable hole through the bracket. Seal the panel cable there and leave a drip loop outside.
3. Bond the panel to the tray with neutral silicone.
4. Tie the board to the holder with cord through the holes, about 10 mm apart, connectors toward the battery. That gap lets the panel cable turn into its plug.
5. Fix the cell in its holder with tape or small ties, and fill spare length with foam. Tape the thermistor to the middle of the cell. Wires run in the gap above it.
6. Put insect mesh on the four pads inside the bottom cap. Do not seal this cap.
7. Fix each cap with two 2.9 × 6.5 mm stainless screws. Drill the pipe before the cell goes in. Longer screws could reach the battery.
8. Fix to a post with two clamps or UV-resistant straps through the slots. For a tree, pass the rope through both triangular ribs and tie the pipe near its top so it hangs upright.

Keep a metal post below the J-pole.

## Limits

- Use the 129.5 mm [MT2-A board](../../MT2/README.md). The 194 mm MT1-E board carries its own cell contacts and does not fit with this holder.
- Cut the pipe to 500 mm for an 18650 or 21700, or 530 mm for the pouch.
- Solder nothing directly to a cell. Buy it with tabs or wires. The holder has no metal contacts. See [cell wiring](../../MT3/README.md#wiring-the-cell). Between a bare cell and the board protector the wires have no protection, so insulate them well.
- The open floor drains water and gives gas a way out. It has not been tested with a failing cell.
- Coat the board, because outside air enters the pipe.

## Rebuild

```sh
pip install trimesh manifold3d networkx scipy
python3 check.py
```

This needs OpenSCAD. It exports every STL and checks fits against several pipe, cell and post sizes. It checks shape only.
