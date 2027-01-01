# MeshTubo v1.0

A solar mesh radio node in a 32 mm PVC pipe. It hears messages from other [MeshCore](https://github.com/meshcore-dev/MeshCore) devices on 868 MHz and repeats them, with nothing to open or press from outside.

**Based on [Karman's Tube Solar](https://meshtastic.es/docs/guias-diy/guia-tubo-solar-karman/)** by Carlos Sancho, a guide to building a whole solar node inside a PVC pipe. Thank you!

![The node on a post, and the inside with the pipe cut open](renders/figure-node.jpg)

**No node has been built and tested yet.** Every figure here comes from a datasheet, a calculation or a simulation.

| | |
|---|---|
| Radio | Semtech LR2021, up to 22 dBm at 868 MHz |
| Two regions | It can hear several spreading factors at once. [Joining two regions](firmware/#joining-two-regions-with-different-spreading-factors) both ways needs custom firmware |
| Processor | Nordic nRF54L10 |
| Cell | One 21700, 5000 mAh, charged to 4.05 V. [Changing one resistor](board/#change-the-charge-limit) makes it 4.10 or 4.20 V |
| Panel | 6 V, 1.5 W, 165 × 65 mm, leaning 15° |
| Antenna | Homemade sleeve dipole inside the pipe, about 3 dBi |
| Size | 32 × 500 mm pipe |
| Parts | About €55 a node for ten |

## Where things are

| Folder | What it holds |
|---|---|
| [`board/`](board/) | KiCad project, schematic, parts and checks |
| [`board/order/`](board/order/) | The files to upload to JLCPCB, and how to order |
| [`enclosure/`](enclosure/) | 3D models, STL files and print settings |
| [`antenna/`](antenna/) | Sizes, how to make and tune it, and a video |
| [`firmware/`](firmware/) | Board definition, how to build and load it |
| [`simulations/`](simulations/) | Sun, antenna, power and signals |
| [`renders/`](renders/) | Blender scene and pictures |
| [`docs/`](docs/) | Guides, in the order you need them, and a PDF manual |

## To build one

1. [Buy the parts](docs/buying.md) and [order the boards](board/order/).
2. [Print the plastic](enclosure/) and [make the antenna](antenna/).
3. [Solder and test the board](docs/testing.md).
4. [Put it together](docs/assembly.md).
5. [Set it up](docs/settings.md) and [install it](docs/installation.md).

Build and test one complete node before you solder the others.

## Credits

The solar tube, with the cell, board and antenna one above the other in a PVC pipe, comes from [Karman's Tube Solar](https://meshtastic.es/docs/guias-diy/guia-tubo-solar-karman/) by Carlos Sancho ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)). The board, models and antenna here are new. The board definition builds on [ZephCore](https://github.com/liquidraver/ZephCore).

## Licence

- **Everything except `firmware/`:** [CC BY-SA 4.0](LICENSE). You can build, change and sell it if you credit MeshTubo and Karman's Tube Solar, say what you changed, and share your version under the same licence.
- **`firmware/`:** [MIT](firmware/LICENSE), like ZephCore.
- **From others:** the connector shapes in `board/Models/` are from KiCad's library (CC BY-SA 4.0, with its design exception), and the weather data in `simulations/` is from Open-Meteo and ERA5 (CC BY 4.0).
