# MeshTubo

**The current board is v1.0, in [`MT3/`](MT3/README.md). Order only the files in [`MT3/jlcpcb/`](MT3/jlcpcb/).** The [technical manual](Manual/MeshTubo-v1.0-manual.pdf) explains the whole node. Everything below describes the older MT1-E board, kept for reference.

## Older board: MT1-E bench engineering package

**Hold production and real-cell use.** The current data set is for CAD inspection, dry fit and controlled battery-emulator validation. No board, cell, assembly or installation was ordered or physically tested. The older MAX17303/E54 plots and stencil are incompatible.

- Read the accompanying PDF and Audit/closure.csv first. All 26 prior findings have a disposition. Physical entries are open. Power/test_matrix.csv and Audit/unit-log.csv are blank for actual instrument results. Do not use a cell for fault tests or connect a grounded cable to CELL_N. Use only a qualified isolated lab fixture.
- design/Node.kicad_pro is the KiCad 10 project with local libraries. Schematic.pdf, Top.png, assembly reference, STEP, BOM, placements and matching plots are in Engineering. All 35 SMT placements face up. C30 is a development site with no paste. Fit the two leaves and qualified TH1 harness manually. The STEP is for electronics clearance, with simplified package solids. It omits wirework, contacts, sensor and enclosure. Mechanical holds the carrier, printable key, mount, fit checks and J-pole jig.
- Engineering/plots contains seven RS-274X layers and one metric plated Excellon file. All 134 holes are plated including six component holes. No non-plated holes exist. Preserve the mask apertures and use the exact F.Paste data in a separately reviewed 0.10 mm stencil. No copper under the LP antenna on either layer. The 20 × 194 × 1.6 mm board assumes two external 1 oz layers, green mask and ENIG. Verify actual stack, mask tolerances, stencil support, surface-mounted module artwork, and supplier rotation conventions before using the data. A1 centre pads remain a supplier check. No turnkey PCBA release is implied.
- Firmware is source for a supervised bench port. The standard path inhibits charging and blocks LoRa TX. The separate emulator builds request 100 or 80 mA. The 4.20 V setting is conditional. The COOL experiment cannot control the PCB. There is no device binary, demonstrated OTA or hardware sign-off. See Firmware/README.md for integration and SWD instructions.
- Audit/budget.csv is an estimate for ten DIY units. It is not a firm landed quote. No extra unit or bench instrument purchase is included. Do not buy against this file before resolving availability, mechanical details and checkout totals.

## Recheck

Work on a copy. sha256sum -c SHA256SUMS checks the original files. bash recheck.sh runs CAD, plot, shunt-path, firmware host, mechanical-interface, RF geometry and SI checks. Its Python environment requires the versions in Audit/versions.txt or compatible, plus KiCad CLI 10.0.8 for strict plot regeneration, C/C++ and Bash. Gerbonara may flag the G90 line after KiCad's Excellon header. All explicit XY coordinates and tools are compared independently with the board. No warning filter is used. Use Mechanical/rerun.sh for the longer OpenSCAD sweep and Solar/README.md for the weather reruns. Geometry, circuit bounds and SI models do not replace measurements. Only the exact checked design is covered. Regenerate plots and checks after any edits.

## Choosing a site

The solar series contains ten winters. Solar/holdout.csv tests fixed 45° mount directions on the final five. At a clear site in Galicia try a bearing of 240° measured clockwise from true north. Check the western horizon and retain the thermal interlock. The load, cell, charge thresholds and winter enclosure model still need real measurements. The alternative 50 mA COOL profile assumes independent temperature information unavailable on this board. It is not a field setting.

## Checking the exports

Engineering/compare_exports.py uses KiCad 10.0.8 to regenerate the electrical netlist, placements, all seven Gerber layers and the drill in a temporary directory. It compares all plotted and drilled data apart from creation times. Other versions of KiCad can change formatting. Review differences before replotting. Engineering/verify.py then reads the actual plotted geometry and checks connectivity, holes, BOM values and paste. The separate Engineering/Assembly.pdf is an aid for a manual build. Use the actual CAD and manufacturer drawings for dimensions. Audit/reconcile.py checks the totals and published scenario counts. The CSV audit checks do not rerun weather or confer a hardware pass.
