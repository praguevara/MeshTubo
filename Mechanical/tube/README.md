# Solar tube parts

![Assembly, cutaway and battery holder](tube.png)

Printed bracket, battery holder and caps for a 32 mm PVC **pressure** pipe (PN16, 2.4 mm wall, 27.2 mm inside). **Do not buy 32 mm drainage pipe:** its 3 mm wall leaves 26 mm and the battery holder does not fit.

**Prototype: nothing here has been printed, load tested or left outdoors yet.**

The layout follows [Karman's Tube Solar](https://meshtastic.es/docs/guias-diy/guia-tubo-solar-karman/) by Carlos Sancho (CC BY-SA 4.0). The geometry is new.

| Part | Solid PETG | Notes |
|---|---:|---|
| `bracket` | 102 g | 165 × 65 × 3 mm panel at 60°. Posts 25-65 mm round or 40 mm square |
| `holder-18650` | 10 g | Bare, tabbed or wired cells up to 18.9 × 70 mm |
| `holder-21700` | 9 g | Up to 21.7 × 73.5 mm |
| `holder-pouch` | 19 g | Up to 25 × 5 × 102 mm |
| `cap-bottom` | 13 g | Vented floor |
| `cap-top-*` | 13-14 g | Plain, SMA or N. A bought PVC cap replaces the plain one |

Print one bracket, one holder and two caps: about 139 g, or €2.64 at €18.99/kg.

## Print

Print `test-ring.stl` and one holder first. The ring should slide on the pipe with little play, and the holder should slide inside it. If not, change `cap_id` and `sleeve_id` in `Tube.scad`.

Use PETG or ASA in the orientation supplied. The model is drawn to print without supports, but no slicer or printer has confirmed it. The bracket needs a 70 × 146 mm bed area and 150 mm of height.

## Assemble

1. Slide the bracket on, 20 mm above the bottom of the pipe. Tighten a hose clamp up to 12 mm wide around the slit collar.
2. With the pipe empty, drill the 7 mm cable hole through the bracket and clean its edge.
3. Bond the panel to the tray with neutral silicone. Check first that its solder joints fall in the openings of the tray. If not, raise it on a thicker layer.
4. Stand the board on the ledge of the holder, connectors toward the battery, and fix it with a small tie through the hole in both. The 10 mm gap lets the panel wires turn into their plug.
5. Fix the cell in its holder with tape or small ties, and fill spare length with foam. Tape the thermistor to the middle of the cell. Wires run in the gap above it, and may be up to 2 mm thick.
6. **Panel cable:** the plug is 9.3 mm across and cannot pass the 7 mm hole. Take a lead with the plug already on it, push its bare wires out through the hole from inside, and join them to the panel cable outside with glue-lined heat shrink. Keep about 150 mm of lead, so the plug can hang out of the bottom of the pipe.
7. Connect the cell and panel plugs outside the pipe. Then slide everything in from the bottom, antenna first, and pull the spare lead back out as it goes. Seal the hole with neutral silicone and leave a drip loop outside.
8. Put insect mesh on the four pads inside the bottom cap. Do not seal this cap.
9. Fix each cap with two 2.9 × 6.5 mm stainless screws. Drill the pipe before the cell goes in. Longer screws could reach the battery.
10. Fix to a post with two clamps or UV-resistant straps through the slots. For a tree, pass the rope through both triangular ribs and tie the pipe near its top so it hangs upright.

## Antenna

Make a sleeve dipole from thin 50 ohm coax and plug it into the socket marked 868:

- **Upper wire:** 73 mm of the coax core, or a 2 mm wire soldered to it.
- **Sleeve:** a metal tube 82 mm long and 8 mm across, going down over the coax. Solder it to the braid at the top and leave the bottom open. Copper tape on a plastic tube works.
- **Position:** tip 3 mm below the top of the pipe. About 300 mm of coax runs straight down the middle.
- **Tuning:** trim the upper wire inside the pipe until the lowest SWR is at 870 MHz.

Do not use stripped coax without a sleeve: it can lose 13 dB. Do not fold the braid tightly back over the jacket: that loses about 4 dB. These sizes come from simulation and have not been built.

End a metal post below 300 mm from the bottom of the pipe. In simulation, a mast that passes the antenna 16 mm from the pipe raises the SWR from 1.4 to 1.7 and takes 5-7 dB from the side behind it.

## Limits

- Use the 100 mm [v1.0 board](../../MT3/README.md). The 194 mm MT1-E board carries its own cell contacts and does not fit with this holder.
- The upper end of the board and the antenna have no printed support yet. Hold them with foam.
- Cut the pipe to 500 mm for an 18650 or 21700, or 530 mm for the pouch.
- Solder nothing directly to a cell. Buy it with tabs or wires. The holder has no metal contacts. See [cell wiring](../../MT3/README.md#wiring-the-cell). Between a bare cell and the board protector the wires have no protection, so insulate them well.
- The open floor drains water and gives gas a way out. It has not been tested with a failing cell.
- Coat the board, because outside air enters the pipe.

## Rebuild

```sh
pip install trimesh manifold3d networkx scipy
python3 check.py
```

This needs OpenSCAD. It exports every STL and checks fits against several pipe, cell and post sizes.

`python3 fit.py` puts the real v1.0 board, its plugs and its cables in the pipe. It needs KiCad 10. The board has 2.4 mm to spare in the narrowest pressure pipe. A whole 5.5 mm panel cable fits, but only just, so use two thin wires inside. Both check shape only.
