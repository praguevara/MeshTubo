# Solar tube parts

![The node on a post, and the inside with the pipe cut open](tube.png)

Pull-out frame, caps and mounts for a 32 mm PVC **pressure** pipe (PN16, 2.4 mm wall, 27.2 mm inside). **Do not buy 32 mm drainage pipe:** its 3 mm wall leaves 26 mm. The battery holder does not fit, and the pull-out frame has no real room.

**Prototype: nothing here has been printed, load tested or left outdoors yet.**

The layout follows [Karman's Tube Solar](https://meshtastic.es/docs/guias-diy/guia-tubo-solar-karman/) by Carlos Sancho (CC BY-SA 4.0). The geometry is new.

![Pull-out frame, assembled and apart](frame.png)

**The pull-out frame** holds the 21700 cell, the v1.0 board and the antenna in the middle of the pipe. Lift the two lips of the bottom cap to take it off and pull the cord, and everything comes out in one piece. Nothing in the pipe or the caps needs a screw. Spring fingers and rings take up the play in pipes from 25.9 to 28 mm inside.

![Snap tongues on the cap and buckle on the frame](snaps.png)

| Part | Solid PETG | Notes |
|---|---:|---|
| `frame-battery` | 10 g | Clip for a 21700 cell up to 21.7 × 73.5 mm, bare, tabbed or wired |
| `frame-tray` | 15 g | Holds the board on all sides |
| `frame-mast` | 10 g | Carries the coax and the antenna tube |
| `frame-ring` (print 2) | 1 g each | Slide on the antenna tube |
| `frame-tipring` | 1 g | Slides on the antenna wire |
| `holder-18650` | 10 g | Bare, tabbed or wired cells up to 18.9 × 70 mm |
| `holder-21700` | 9 g | Simpler holder without the frame, up to 21.7 × 73.5 mm |
| `holder-pouch` | 19 g | Up to 25 × 5 × 102 mm |
| `cap-bottom` | 17 g | Vented floor, open back so the pipe lies flat on a post. Clicks onto the pipe |
| `cap-top-*` | 13-14 g | Plain, SMA or N. Glued on. A bought PVC cap replaces the plain one |
| `test-ring` | 8 g | Fit test and drill guide |
| `standoff` (print 2) | 30 g each | Only for tall metal masts. 25-65 mm round |
| `bracket` | 104 g | Only for shade or the north. Tilts the panel to 60°. Posts 25-65 mm round or 40 mm square |

Print the frame and two caps: about 68 g, or €1.16 at €16.99/kg. Two standoffs add 60 g. For an 18650 or a pouch, print its holder instead of the frame.

## Which mount

![Zip-tie mount on a short post, and with standoffs on a tall mast](mounts.png)

| Place | Mount | Extra parts to print |
|---|---|---|
| Wooden post, branch, or a metal post that **ends 230-270 mm above the bottom of the pipe** | Ties round the pipe and the post | None |
| Metal mast taller than that | Two standoffs, each tied to the pipe and to the mast | 60 g |
| Shade that takes up to half the light | Tilted `bracket`, on a post that ends below 300 mm | 104 g |

With ties only, the PVC pipe itself is tied to the post and no printed part carries weight. With standoffs, the pipe and the mast each have their own tie.

**Never tie the pipe straight to a metal mast that runs past the antenna.** Simulated, with the panel flat on the pipe:

| Metal post | SWR | Average signal | Weakest direction |
|---|---|---|---|
| None | 1.5 | 3.1 dBi | 2.6 dBi |
| Touching, ends at 250 mm | 1.5 | 3.4 dBi | 2.6 dBi |
| Touching, ends at 300 mm | 1.6 | 2.3 dBi | 1.2 dBi |
| Touching, runs past the antenna | 3 to 5 | 1.4 dBi | −13 dBi |
| Past the antenna, on 40 mm standoffs | 1.7 | 3.3 dBi | −3.5 dBi, behind the mast |

The panel lies flat against the pipe. In ten simulated winters, facing south in open sky, that gave no outage at eight of nine sites. With half the light it does worse than a tilted panel. See [`Solar/v1`](../../Solar/v1/README.md).

## Print

**Print these first, in this order:** `test-ring`, one `frame-ring`, then `frame-battery` and `frame-tray` together. The test ring should slide on the pipe with little play, and the frame ring should slide on the 8 mm tube and into the pipe. Click the tray into the battery clip and open it about ten times. If something is tight or loose, change `cap_id` and `sleeve_id` in `Tube.scad`, or `reach` in `Frame.scad`.

Black PETG works for every part. Dry it first. Do not use carbon-fibre PETG near the antenna. ASA lasts longer in strong sun, so it is a little better for the bottom cap.

| Part | Walls and infill | Brim |
|---|---|---|
| `standoff` | 5 walls, 40 % | None |
| `bracket` | 4 walls, 25 % | 5 mm |
| `frame-battery`, `frame-tray` | 4 walls, 100 % | 5 mm, outside only |
| `frame-mast` | 3 walls, 25 % | Only at the four corners |
| Rings | 3 walls, 100 % | None |
| Caps, `test-ring` | 4 walls, 25 % | None |

Use a 0.4 mm nozzle, 0.2 mm layers, 235-245 °C, bed at 80 °C, little fan, and slow outer walls (25-30 mm/s) for strong layers. Set elephant-foot compensation to 0.2 mm. Print every part as supplied, with no supports. The mast is 181 mm long. The bracket needs a 70 × 146 mm bed area and 150 mm of height.

## Assemble

1. **Pipe:** cut it to 500 mm. Pressure pipe is often grey. Paint it white with a paint that has no metal in it, or the cell runs about 10 °C hotter in summer. Leave it grey only on cold mountains. Push the empty tray through the pipe to check the bore.
2. **Holes:** draw a line down the front of the pipe, where the panel will go. Push the test ring onto the bottom of the pipe and drill the two 6 mm cap holes through it, **at the two sides, 90° from the line**. Drill the 7 mm cable hole 89 mm above the bottom, **12.5 mm to the right of the line** as you look at it, pointing at the middle of the pipe. The panel will cover it. Clean all the edges, inside too.
3. **Panel cable:** the plug is 9.3 mm across and cannot pass the 7 mm hole. Take two thin wires, up to 1.7 mm thick, with the plug already on them. Pull the bare ends out through the hole from inside with a stiff wire. **Leave 150 mm inside**, or you cannot unplug it later. Join them to the panel cable outside with glue-lined heat shrink, beside the pipe, where the panel will hide the joint. Seal the hole with neutral silicone and leave a drip loop.
4. **Panel:** stand it upright on the line, from 50 to 215 mm above the bottom of the pipe. Two pads of foam tape about 2 mm thick keep its solder joints off the pipe. Fill the gap along both sides with neutral silicone. Put a 2.5 mm tie round each end, on the very edge: a tie across the cells costs power.
5. **Antenna:** make it and put it on the mast with its rings and a small cable tie, as in the [video](../../Manual/antenna/sleeve-dipole.mp4). Wrap a turn of tape above and below each ring so they cannot slide.
6. **Board:** push the tray into the battery clip until its buckle clicks. Lay the board in the tray from the front and push it down into its slot. Push the mast in from above until it clicks. Its lip holds the top edge of the board. Plug the antenna into the socket marked 868. You only open a buckle to replace a board: push both arms in through the side windows with thin pliers, tips under 2.8 mm.
7. **Cell:** put the + end towards the board and snap it into the clip, with a ribbon behind it to pull it out later. Fill spare length with foam. Tape the thermistor to its open face, halfway up, with no wire crossing over it. Tie a cord through the hole in the foot.
8. **Slide in:** plug in the cell. Turn the frame so its **open side faces the panel**, on the line you drew. The other way round it crushes the wires. Slide it in from the bottom, antenna first, until only the cell clip and the board's plugs stick out. Plug in the panel. Push the frame home and guide the spare lead in front of the cell.
9. **Try it before you glue anything.** Rest the top cap in place and tune the antenna. Check that it charges and reaches another node.
10. **Caps:** glue the top cap on. It never has to come off. PVC cement does not hold PETG, so use it only for a bought PVC cap, and neutral silicone for a printed one. For the bottom cap, cut a 26 mm disc of insect mesh and glue it to the four pads. It must sit inside the pipe, not under its edge, or the cap will not click. Push the cap on until both studs click into their holes. Do not seal it.
11. **Mount:** leave 0.5 m free below the pipe so the frame can come out. The panel faces south.
    - **Ties only:** lay the back of the pipe on the post, with the open back of the cap against it and a strip of rubber between them so it cannot turn. Put one tie below the panel, at 31-39 mm, and two above it, at 220-245 mm. Use black UV-resistant ties, 7.6 mm wide and 370 mm long. That is enough for posts up to 65 mm.
    - **Standoffs:** put one below the panel, at 22-46 mm, and one above it, at 218-242 mm. Tie each to the pipe through one slot and to the mast through the other. Tune the antenna on the mast, because the mast shifts it.
    - **Hard to reach:** use stainless hose clamps instead, up to 12 mm wide. They pass through the standoff too. For ties only, a 50-70 mm clamp suits a 40 mm post.
    - **Trees:** use two places on a branch or trunk. If it hangs from one rope it turns. Loosen the ties once a year, because the tree grows.

**With the tilted bracket instead:** slide it onto the pipe until it touches the test ring, which sets 20 mm, and tighten a hose clamp up to 12 mm wide round its slit collar. Drill the 7 mm cable hole through it, in the middle. Bond the panel to its tray with neutral silicone. Fix it to the post with two clamps through its slots, and tighten the collar again after the first hot week.

To take the frame out, lift the two lips of the bottom cap, pull the cord until the board's plugs show, and unplug the panel.

## Antenna

Make a sleeve dipole from thin 50 ohm coax and plug it into the socket marked 868. **[Watch the step-by-step video](../../Manual/antenna/sleeve-dipole.mp4)** (2.5 minutes, no sound).

- **Upper wire:** 73 mm of the coax core, or a 2 mm wire soldered to it.
- **Sleeve:** a metal tube 82 mm long and 8 mm across, going down over the coax. Solder it to the braid at the top and leave the bottom open. Copper tape on a plastic tube works.
- **Position:** tip 3 mm below the top of the pipe. About 300 mm of coax runs straight down the middle.
- **Tuning:** trim the upper wire inside the pipe, on its printed mast, until the lowest SWR is at 870 MHz.

Do not use stripped coax without a sleeve: it can lose 13 dB. Do not fold the braid tightly back over the jacket: that loses about 4 dB. These sizes come from simulation and have not been built.

For metal posts and masts, see [Which mount](#which-mount).

## Limits

- Use the 100 mm [v1.0 board](../../MT3/README.md). The 194 mm MT1-E board carries its own cell contacts and does not fit with this holder.
- The frame fits only the 21700 cell. With the other holders, tie the board to the ledge and hold its upper end and the antenna with foam.
- The plastic around the antenna is not in the simulation, so tune with it in place.
- Cut the pipe to 500 mm for an 18650 or 21700, or 530 mm for the pouch.
- Solder nothing directly to a cell. Buy it with tabs or wires. The holder has no metal contacts. See [cell wiring](../../MT3/README.md#wiring-the-cell). Between a bare cell and the board protector the wires have no protection, so insulate them well.
- The open floor drains water and gives gas a way out. It has not been tested with a failing cell.
- The snaps have only been checked on the computer. Before you print a set, click the cap and one buckle on and off about ten times. PETG gets brittle in strong sun, so ASA is a little better for the bottom cap.
- Coat the board, because outside air enters the pipe.

## Rebuild

```sh
pip install trimesh manifold3d networkx scipy
python3 check.py
```

This needs OpenSCAD. It exports every STL and checks fits against several pipe, cell and post sizes.

`python3 fit.py` puts the real v1.0 board, its plugs and its cables in the pipe. It needs KiCad 10. The board has 2.4 mm to spare in the narrowest pressure pipe. A whole 5.5 mm panel cable fits, but only just, so use two thin wires inside. `python3 frame_fit.py` exports the frame and checks it with the same board. All three check shape only. `frame_fit.py` also allows for printing error and for the largest board JLCPCB may deliver.

Strength was calculated apart, for PETG: the highest stress is about 14 MPa in the cap snaps and 18 MPa in the spring fingers in the narrowest pipe. Data sheets give 13 to 29 MPa between printed layers, so **choose a PETG with strong layers and print it hot**.
