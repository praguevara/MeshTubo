# Solar tube parts

![Assembly, cutaway and battery holder](tube.png)

Printed bracket, pull-out frame and caps for a 32 mm PVC **pressure** pipe (PN16, 2.4 mm wall, 27.2 mm inside). **Do not buy 32 mm drainage pipe:** its 3 mm wall leaves 26 mm. The battery holder does not fit, and the pull-out frame has no real room.

**Prototype: nothing here has been printed, load tested or left outdoors yet.**

The layout follows [Karman's Tube Solar](https://meshtastic.es/docs/guias-diy/guia-tubo-solar-karman/) by Carlos Sancho (CC BY-SA 4.0). The geometry is new.

![Pull-out frame, assembled and apart](frame.png)

**The pull-out frame** holds the 21700 cell, the v1.0 board and the antenna in the middle of the pipe. Lift the two lips of the bottom cap to take it off and pull the cord, and everything comes out in one piece. Nothing in the pipe or the caps needs a screw. Spring fingers and rings take up the play in pipes from 26.2 to 28.8 mm inside.

![Snap tongues on the cap and buckle on the frame](snaps.png)

| Part | Solid PETG | Notes |
|---|---:|---|
| `bracket` | 102 g | 165 × 65 × 3 mm panel at 60°. Posts 25-65 mm round or 40 mm square |
| `frame-battery` | 11 g | Clip for a 21700 cell up to 21.7 × 73.5 mm, bare, tabbed or wired |
| `frame-tray` | 16 g | Holds the board on all sides |
| `frame-mast` | 10 g | Carries the coax and the antenna tube |
| `frame-ring` (print 2) | 1 g each | Slide on the antenna tube |
| `frame-tipring` | 1 g | Slides on the antenna wire |
| `holder-18650` | 10 g | Bare, tabbed or wired cells up to 18.9 × 70 mm |
| `holder-21700` | 9 g | Simpler holder without the frame, up to 21.7 × 73.5 mm |
| `holder-pouch` | 19 g | Up to 25 × 5 × 102 mm |
| `cap-bottom` | 18 g | Vented floor. Clicks onto the pipe |
| `cap-top-*` | 13-14 g | Plain, SMA or N. Glued on. A bought PVC cap replaces the plain one |
| `test-ring` | 8 g | Fit test and drill guide |

Print one bracket, the frame and two caps: about 174 g, or €3.31 at €18.99/kg. For an 18650 or a pouch, print its holder instead of the frame.

## Print

Print `test-ring.stl`, `frame-battery.stl` and one `frame-ring.stl` first. The test ring should slide on the pipe with little play. The other two should slide inside with light pressure and not rattle. If not, change `cap_id` and `sleeve_id` in `Tube.scad`, or `reach` in `Frame.scad`.

Use PETG or ASA in the orientation supplied. The model is drawn to print without supports, but no slicer or printer has confirmed it. The bracket needs a 70 × 146 mm bed area and 150 mm of height. The mast lies flat and is 167 mm long. Use a brim for the battery clip and the tray, because they stand on little area.

## Assemble

1. Slide the bracket on, 20 mm above the bottom of the pipe. Tighten a hose clamp up to 12 mm wide around the slit collar.
2. With the pipe empty, drill the 7 mm cable hole through the bracket. Push the test ring onto the bottom of the pipe and drill the two 6 mm cap holes through it. Clean all the edges, inside too.
3. Bond the panel to the tray with neutral silicone. Check first that its solder joints fall in the openings of the tray. If not, raise it on a thicker layer.
4. **Antenna:** make it and put it on the mast with its rings and a small cable tie, as in the [video](../../Manual/antenna/sleeve-dipole.mp4).
5. **Board:** push the tray into the battery clip until its buckle clicks. Lay the board in the tray from the front and push it down into its slot. Push the mast in from above until it clicks. Its lip holds the top edge of the board. To open a buckle, squeeze its two arms through the side windows. Plug the antenna into the socket marked 868.
6. **Cell:** snap it into the clip and fill spare length with foam. Tape the thermistor to one side of its open face, halfway up. Tie a cord through the hole in the foot.
7. **Panel cable:** the plug is 9.3 mm across and cannot pass the 7 mm hole. Take two thin wires, up to 1.7 mm thick, with the plug already on them. Push the bare ends out through the hole from inside, and join them to the panel cable outside with glue-lined heat shrink. Leave 120 mm inside, so the plug can hang out of the bottom of the pipe. Seal the hole with neutral silicone and leave a drip loop outside.
8. Connect the cell and the panel, then slide the frame in from the bottom, antenna first. The spare lead folds down in front of the cell. To take the frame out, pull it until the board shows and unplug the panel.
9. Put insect mesh on the four pads inside the bottom cap. Do not seal this cap.
10. Glue the top cap on. It never has to come off. PVC cement does not hold PETG, so use it only for a bought PVC cap, and neutral silicone for a printed one. Push the bottom cap on until both studs click into their holes.
11. Fix to a post with two clamps or UV-resistant straps through the slots. For a tree, pass the rope through both triangular ribs and tie the pipe near its top so it hangs upright.

## Antenna

Make a sleeve dipole from thin 50 ohm coax and plug it into the socket marked 868. **[Watch the step-by-step video](../../Manual/antenna/sleeve-dipole.mp4)** (2.5 minutes, no sound).

- **Upper wire:** 73 mm of the coax core, or a 2 mm wire soldered to it.
- **Sleeve:** a metal tube 82 mm long and 8 mm across, going down over the coax. Solder it to the braid at the top and leave the bottom open. Copper tape on a plastic tube works.
- **Position:** tip 3 mm below the top of the pipe. About 300 mm of coax runs straight down the middle.
- **Tuning:** trim the upper wire inside the pipe, on its printed mast, until the lowest SWR is at 870 MHz.

Do not use stripped coax without a sleeve: it can lose 13 dB. Do not fold the braid tightly back over the jacket: that loses about 4 dB. These sizes come from simulation and have not been built.

End a metal post below 300 mm from the bottom of the pipe. In simulation, a mast that passes the antenna 16 mm from the pipe raises the SWR from 1.4 to 1.7 and takes 5-7 dB from the side behind it.

## Limits

- Use the 100 mm [v1.0 board](../../MT3/README.md). The 194 mm MT1-E board carries its own cell contacts and does not fit with this holder.
- The frame fits only the 21700 cell. With the other holders, tie the board to the ledge and hold its upper end and the antenna with foam.
- The plastic around the antenna is not in the simulation, so tune with it in place.
- Cut the pipe to 500 mm for an 18650 or 21700, or 530 mm for the pouch.
- Solder nothing directly to a cell. Buy it with tabs or wires. The holder has no metal contacts. See [cell wiring](../../MT3/README.md#wiring-the-cell). Between a bare cell and the board protector the wires have no protection, so insulate them well.
- The open floor drains water and gives gas a way out. It has not been tested with a failing cell.
- The snaps have only been checked on the computer. Before you print a set, click the cap and one buckle on and off about ten times. PETG gets brittle in strong sun, so ASA is better for the bottom cap.
- Coat the board, because outside air enters the pipe.

## Rebuild

```sh
pip install trimesh manifold3d networkx scipy
python3 check.py
```

This needs OpenSCAD. It exports every STL and checks fits against several pipe, cell and post sizes.

`python3 fit.py` puts the real v1.0 board, its plugs and its cables in the pipe. It needs KiCad 10. The board has 2.4 mm to spare in the narrowest pressure pipe. A whole 5.5 mm panel cable fits, but only just, so use two thin wires inside. `python3 frame_fit.py` exports the frame and checks it with the same board. All three check shape only, not spring force or strength.
