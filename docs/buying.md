# Buying the parts

Quantities are for ten nodes with a spare or two. Prices are in [`prices.csv`](prices.csv). The small parts on the board come fitted by JLCPCB: see [the order](../board/order/).

| Part | Exact type | Buy |
|---|---|---:|
| Radio | Ebyte E80-**900M**2212S(LR2021) | 11 |
| Processor | Ebyte E73-2G4M54**LP**(10). The LP(15) also fits. The LX versions do not | 11 |
| Cell | Samsung 50E 21700, with welded U tags | 11 |
| Panel | 6 V, 1.5 W, 165 × 65 mm, up to 3 mm thick | 11 |
| Antenna cable | RG178, 50 cm, **IPEX-1** plug on one end. Not IPEX-4, not the thin 1.13 mm cable | 12 |
| Antenna sleeve | Brass or copper tube, 8 mm across, 82 mm for each node | 1 m |
| Antenna upper wire | Brass or copper, 1.8 to 2 mm across, 78 mm for each node. Solid wire or thin tube | 1 m |
| Cell lead | JST PH 2.0 mm, 2 pins (PHR-2), 200 mm | 12 |
| Panel lead | JST XH 2.5 mm, 2 pins (XHP-2), 200 mm, wires up to 1.7 mm thick | 12 |
| Thermistor | 10 k 1 %, **B 3950**, bead up to 2.5 mm, insulated leads of 100 mm | 12 |
| Pin header | 1 × 7, 2.54 mm | 10 |
| Pipe | 32 mm PVC **pressure** pipe, PN16, 2.4 mm wall. **Not drainage pipe**, which is 26 mm inside | 3 bars of 2.5 m |
| Top cap | 32 mm PVC **pressure** cap, glued on. Or [print one](../enclosure/). The bottom cap is always printed, because it has the vents | 10 |
| Filament | PETG, black | 2 kg |
| Ties | UV-resistant, 7.6 × 370 mm, and some 2.5 mm wide | 100 |
| Outdoor cable | 2 cores, rubber (H05RN-F) | 3 m |
| Sealing | Glue-lined heat shrink, neutral silicone, insect mesh, acrylic board coating, PVC cement for a bought cap | |
| Paint | White, for plastic, with no metal in it. Not for cold mountains | 1 can |
| Inside the frame | Kapton or other heat-proof tape, thin cord, ribbon, a little foam | |
| On a post | 2 mm rubber strip, to go between the pipe and the post | |

**Tools**

| Tool | Exact type |
|---|---|
| Solder paste | **Sn42Bi58** or Sn42Bi57.6Ag0.4, which melt at 138 °C. Never mix in leaded solder |
| Hot plate and iron | Any that hold 175 °C and take lead-free wire |
| Probe | Raspberry Pi Debug Probe. It is also the serial adapter |
| Antenna tuning | NanoVNA, and two solid adapters from **SMA male** to **IPEX-1 male**, also sold as U.FL or IPX. The IPEX side is a small gold ring with a pin inside. Not RP-SMA, not IPEX-4, and not the usual SMA to IPEX cable, which ends in the same plug as the antenna |
| Soldering | Lead-free wire, flux, isopropyl alcohol, a magnifier |
| First board's tests | Multimeter with a 10 A range, and resistors: 2.7 k, 10 k, 43 k, one of 12 Ω, 5 W, and one of 47 Ω, 1 W. No bench supply: the panel does that job. See [testing](testing.md) |
| Radio test | Another MeshCore device, set to the same radio values |
| Pipe | Saw, and drill bits of 6 and 7 mm |

## Where from

- **Modules:** Ebyte's own shop.
- **Cells and solder paste:** a shop inside the EU, such as [NKON](https://www.nkon.nl/).
- **Panels, antenna cable, leads and thermistors:** AliExpress, all in one basket.
- **Pipe, caps, antenna metal, ties, cable, silicone:** a local shop. These references are from Leroy Merlin Spain. The sizes and prices come from search results in January 2027, so check them on the page:

| Part | Reference | Price |
|---|---|---:|
| PVC pressure pipe, 32 mm, 2.4 mm wall, 2.5 m | [12400843](https://www.leroymerlin.es/productos/tubo-de-pvc-presion-de-32-mm-y-2-5-m-12400843.html) | €4.28 |
| PVC pressure cap, 32 mm | [12165552](https://www.leroymerlin.es/productos/tapon-hembra-32-mm-de-12165552.html) | €0.32 |
| Sleeve: brass tube, 8 mm, 0.5 mm wall, 1 m. **Check that it is hollow** | [87477124](https://www.leroymerlin.es/productos/perfil-forma-de-redondo-de-laton-en-bruto-dorado-standers-8-mm-x-l-1-m-87477124.html) | €17.39 |
| Upper wire: brass tube, 2 mm, 0.3 mm wall, 1 m | [632765](https://www.leroymerlin.es/productos/perfil-forma-redonda-de-laton-en-bruto-barnizado-632765.html) | €1.95 |

**Import charges:** parcels from outside the EU worth up to €150 pay €3 duty and a €2 fee, plus VAT, for each type of product, not for each piece. "Ships from Spain", or from another EU country, is better when it costs less than €6 more per type.
