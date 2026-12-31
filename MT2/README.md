# MT2-A: shorter board for a wired cell

![Front and back](board.png)

20 × 129.5 mm, two layers. It replaces the 194 mm MT1-E when the cell sits in its own [holder](../Mechanical/tube/README.md). **Prototype layout: not ordered, assembled or measured.**

## What changed from MT1-E

- The cell contacts and the 75 mm of board under the cell are gone.
- `BT1` is a side-entry JST PH socket (2.0 mm) for the battery. `J1` is a side-entry JST XH socket (2.5 mm) for the panel. The different sizes stop the two plugs being swapped.
- One 3.2 mm hole ties the board to the battery holder. Two 2.2 mm holes at the radio end can hold the antenna support.
- Polarity is printed on both sides.

The electronics are the same: same nets, same 35 SMT parts and same positions. The MT1-E firmware pin map and probe points still apply, apart from `BT1` and `J1`. So do its [open qualification points](../README.md).

## Before connecting a cell

**Check the polarity of the battery plug with a meter.** Sellers wire JST PH plugs both ways round, and this board has no reverse-battery protection. Swap the crimps if it does not match the markings.

`TH1` stays a soldered pair of wires. Tape the sensor to the middle of the cell.

## Files

| Path | Use |
|---|---|
| `Node.kicad_pro` | KiCad 10 project |
| `fab/plots/` | Gerbers and drill file. The drill file includes three unplated holes |
| `fab/BOM.csv`, `fab/placements.csv` | Parts and SMT positions. Solder `BT1` and `J1` by hand |
| `fab/Schematic.pdf`, `fab/MT2-A.step` | Schematic and 3D board |

Run `bash check.sh` after any edit. It runs ERC and DRC, exports the factory files, then checks the plots for opens, shorts and any difference from the MT1-E electronics.
