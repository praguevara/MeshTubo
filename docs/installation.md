# Installing the node

Face the panel **south** and keep the pipe upright, with the vented cap at the bottom. Leave 0.5 m free below it so the frame can come out. Height and a clear view matter more than power.

## Which mount

![Ties only on a short post, and standoffs on a tall mast](../renders/figure-mounts.jpg)

| Place | Mount |
|---|---|
| Wood, or a metal post that **ends 215-270 mm above the bottom of the pipe** | Ties round the pipe and the post |
| Metal mast taller than that | Two printed standoffs, each tied to the pipe and to the mast |

**Never tie the pipe straight to a metal mast that runs past the antenna.** The antenna then works badly: see [the numbers](../simulations/antenna/#metal-posts).

- **Ties only:** lay the back of the pipe on the post, with the open back of the cap against it. Put a 2 mm rubber strip between them at each tie. Put one tie below the panel holder, at 26-34 mm, and one or two above it, from 204 mm. Ties of 7.6 × 370 mm reach round posts up to 65 mm.
- **Standoffs:** put one below the panel holder, at 20-44 mm, and one above it, at 197-221 mm. They fit masts of 25-65 mm. Tune the antenna on the mast, because the mast shifts it.
- **Hard to reach:** use stainless hose clamps up to 12 mm wide in place of ties. They pass through the standoffs too.
- **Trees:** tie it in two places so it cannot turn. Loosen the ties once a year, because the tree grows.

## Choosing the place

| Place | Advice |
|---|---|
| Any | The 1.5 W panel needs half the light in Madrid, the south and the east, and about 80 % in the north. See [the sun study](../simulations/solar/) |
| Shade or trees | Use a 2 W panel and its [holder](../enclosure/). It copes with a third of the light, or 60 % in the north |
| Mountains | [R3 changed to 100 k](../board/#change-the-cold-limit), so that it charges in the cold. Grey pipe, which warms the cell. Hose clamps and a safety cord. Expect ice |
| Hot places | White pipe |

Get the owner's permission. The node has no lightning protection, and no mount has been tested in wind.

## Care

Once a year, before winter: clean the panel, clear the vents, check the silicone, replace brittle ties, and read the cell voltage by radio.

| Symptom | Likely cause | What to do |
|---|---|---|
| Dead with a new cell | The protector is asleep | Connect the panel in the sun for a moment |
| Dead at night, alive in the sun | Empty cell, or shorted thermistor leads | Measure the cell. The thermistor must read 10 k at 25 °C |
| Does not charge in the sun | Cell too cold or too hot, panel reversed, or the charger's 6-hour limit | Check the plug with a meter. Wait for the next morning |
| Resets when transmitting | Low cell voltage | `set lowbatt on` |
| Hears nobody | Other radio settings, or the antenna in the wrong socket | Compare `get radio` with a node that works. Use the socket marked 868 |
| Short range on one side | A metal post beside the antenna | Raise the node or shorten the post |
| Wrong battery reading | Not calibrated | `set adc.multiplier target ...` |

**Cell safety:** do not use a cell that is dented, swollen or has been below 2 V. Take old cells to a battery collection point.
